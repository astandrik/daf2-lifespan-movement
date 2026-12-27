"""Find the exact switch on the recorded lists, and a common-worst proof
for all mixtures in the unrestricted problem. No floating search."""
from fractions import Fraction as F
from pathlib import Path
import sys,json,csv
from scalar import groups,included
from transport import Transport,score
import numpy as np

def mass(w,c):
    i,j,z=np.array(w['plan'],dtype=np.int64).T
    return F(int(z@c[i,j].astype('int64')),w['total'])

def switch(tr,a,b):
    lo=F(0)
    net=np.minimum(a,b)
    gap=np.abs(a-b)
    log=[]
    while True:
        p,q=lo.numerator,lo.denominator
        # Minimize 2*q times the score, never a rounded weight.
        price=2*q*net.astype(np.int64)+p*gap.astype(np.int64)
        value,w=tr.solve(price,low=-2*q,high=2*q)
        offset=mass(w,net)
        slope=mass(w,gap)/2
        log.append(dict(weight=str(lo),value=str(value/(2*q)),offset=str(offset),slope=str(slope)))
        assert value/(2*q)==offset+lo*slope
        if value==0:
            assert slope>0 and 0<lo<1
            return dict(trace=log,root=str(lo),witness=w)
        assert value<0 and slope>0
        nxt=-offset/slope
        assert lo<nxt<1
        lo=nxt

def shared(tr,c):
    # Optimize net among maximum-loss tables through an interior scalar price.
    # Direct exact checks against the two separate scalar optima are mandatory.
    val,w=tr.solve(c+np.minimum(c,0),low=-2,high=1)
    counts=[mass(w,(c==level).astype('int8')) for level in (-1,0,1)]
    assert sum(counts)==1 and counts[2]-2*counts[0]==val
    return counts,w

def run(src,exe,dest):
    data={}
    tab=list(csv.DictReader((dest/'separate.csv').open()))
    with Transport(exe) as tr:
        for tag in ('O','S'):
            x,y=(included(g) for g in groups(src,tag))
            a,b=[score(x,y,which=z) for z in ('T','V')]
            p,w=shared(tr,a)
            q,t=shared(tr,b)
            for z,prob in zip('TV',(p,q)):
                row=next(r for r in tab if r['study']==tag and r['endpoint']==z)
                assert prob[0]==F(row['maxLoss']) and prob[2]-prob[0]==F(row['B'])
            rank=list(reversed(q))
            i=j=0
            u,v=p.copy(),rank.copy()
            mass_signs=[]
            while i<3 and j<3:
                z=min(u[i],v[j])
                if z:mass_signs.append((i-1,1-j,z))
                u[i]-=z
                v[j]-=z
                if not u[i]:i+=1
                if not v[j]:j+=1
            assert sum(z for _,_,z in mass_signs)==1
            low=sum(z*min(i,j) for i,j,z in mass_signs)
            high=sum(z*(i+j)/2 for i,j,z in mass_signs)
            assert high>0
            assert low==max(-1,-p[0]-q[0],2*high-1)
            rec=dict(free_low=str(low),free_mean=str(high),
                     common=dict(T=w,V=t),pairs=[[i,j,str(z)]for i,j,z in mass_signs])
            if low<0:
                rec['free_root']=str(-low/(high-low))
                rec['linked']=switch(tr,a,b)
                print(rec['linked']['trace'],flush=True)
            data[tag]=rec
            print(tag,'complete free',low,high,rec.get('free_root'),flush=True)
    (dest/'switch.json').write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
