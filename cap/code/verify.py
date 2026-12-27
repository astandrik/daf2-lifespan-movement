"""Standard-library checks for the Statzer inclusion cap and random subset.
No use of the search code or its price functions.
"""
import csv, sys, math, json, argparse
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter
from math import comb

ROOT=Path(__file__).resolve().parents[2]
U=10**6
N,M=768,1131
A=Q(256,377)
B=Q(47,63)
D=Q(88,115)
E=Q(11,13)
LAMBDA=Q(288978,312985)
SETTINGS=[('low','left',A),('low','right',B),('mid','left',B),('mid','right',E),
          ('low','keep1130',Q(N,1130)),('keep1004','pairs',Q(N,1004)),
          ('keep1003','pairs',Q(N,1003))]

def table(file,header):
    with file.open() as f:
        data=csv.reader(f)
        assert next(data)==header.split()
        return list(data)

def normalized():
    data={s:{} for s in 'XY'}
    with (ROOT/'base/data/input.csv').open() as f:
        for r in csv.DictReader(f):
            if r['archive']!='S' or r['flagged']!='0' or int(r['V'])<0:continue
            i=int(r['line'])
            side=data[r['arm']]
            assert i not in side
            side[i]=int(r['T']),int(r['V'])
    assert [len(g)for g in data.values()]==[N,M]
    return data

def gain(x,y):
    return x-y>=U and 10*(x-y)>=y

def price_sets(data):
    x,y=data.values()
    def scalar(k,a,b):
        assert a<=b
        low=sum(row[k]>=a for row in x.values())
        high=sum(row[k]>=b for row in x.values())
        j={i for i,r in y.items()if not gain(r[k],a) and gain(b,r[k])}
        h={i for i,r in y.items()if not gain(r[k],b)}
        assert j<=h
        return [low,high,len(j),len(h)],j,h
    t,_,_=scalar(0,32824120,39664641)
    minus,jm,hm=scalar(1,25057789,30261678)
    central,j,h=scalar(1,25407454,30682789)
    plus,jp,hp=scalar(1,26261678,31740787)
    assert t==[615,495,857,1071]
    assert (minus,central,plus)==([567,454,801,1009],[562,439,816,1027],[546,408,860,1046])
    assert jm<j<jp<hm<h<hp
    neg=(j-jm)|(h-hm)
    pos=(jp-j)|(hp-h)
    assert not neg&pos and len(neg)==33 and len(pos)==63
    # Lower counts for the joint objective despite unknown chronological links.
    a=(31331308,30682789)
    b=(39664641,38331308)
    lower=[sum(v>=av for t,v in x.values())-sum(av<=t<at for t,v in x.values())
           for at,av in [a,b]]
    for z,is_j in [(34464439,True),(43631106,False)]:
        def enters(k,y):
            return not gain(y,a[k]) and gain(b[k],y) if is_j else not gain(y,b[k])
        assert all(enters(0,t) for t,v in y.values()if t<z)
        lower.append(sum(t<z for t,v in y.values())-sum(v<z and not enters(1,v) for t,v in y.values()))
    assert lower==[436,219,797,1067]
    return dict(T=t,Vminus=minus,V=central,Vplus=plus,joint=lower)

def check_links(data,path):
    linked={s:{}for s in data}
    owners={s:[]for s in data}
    for s,i,j in table(path/'links.csv','arm T_line V_line'):
        i,j=int(i),int(j)
        assert i in data[s] and i not in linked[s] and j in data[s]
        t,v=data[s][i][0],data[s][j][1]
        assert 0<=v<=t
        linked[s][i]=t,v
        owners[s].append(j)
    for s,g in data.items():
        assert linked[s].keys()==g.keys() and sorted(owners[s])==sorted(g)
    return linked

def target(p):
    return (342-334*p,max(233-419*p,186-356*p),-113-398*p)

def score(p,l):
    t,v,c=target(p)
    return ((1-l)*c+l*(t+v)/2)/N

def upper(linked,path,name,p):
    x,y=linked.values()
    dx,dy=p.denominator,p.numerator
    cx=Counter()
    cy=Counter()
    seen=set()
    st=sv=sc=0
    for i,j,w in table(path/(name+'.csv'),'X_line Y_line weight'):
        i,j,w=map(int,(i,j,w))
        assert i in x and j in y and (i,j)not in seen and w>0
        seen.add((i,j))
        cx[i]+=w
        cy[j]+=w
        a,b=(int(gain(t,u))-int(gain(u,t)) for t,u in zip(x[i],y[j]))
        st+=a*w
        sv+=b*w
        sc+=min(a,b)*w
    assert cx==Counter({i:dx for i in x}) and max(cy.values())<=dy
    if name=='pairs' or name.startswith('keep'):
        q=int(path.name[4:]) if name=='pairs' else 1130
        assert p==Q(N,q) and len(cy)==q and set(cy.values())=={dy}
        missing=set(y)-cy.keys()
        label={int(i):int(j)for arm,i,j in table(path/'links.csv','arm T_line V_line')if arm=='Y'}
        assert all(label[i]==i for i in missing)
        orig=normalized()['Y']
        expected={427} if q==1130 else set(sorted(orig,key=lambda i:(*orig[i],i))[:M-q])
        assert missing==expected
    actual=tuple(Q(z,dx)for z in (st,sv,sc))
    assert actual==target(p),(path.name,name,actual,target(p))
    return dict(atom_counts=[st,sv,sc],row_units=dx,cap_units=dy,
                used=len(cy),positive_cells=len(seen),cap=str(p))

def uniform():
    # Choose a uniform N-subset of M. i,j count hits in disjoint bands.
    numer=den=0
    for i in range(34):
        for j in range(64):
            ways=comb(33,i)*comb(63,j)*comb(M-96,N-i-j)
            numer+=ways*max(0,20-i,j-47)
            den+=ways
    assert den==comb(M,N)
    delta=Q(numer,den)
    assert Q(44189548,10**8)<delta<Q(44189549,10**8)
    l=Q(923,1000)
    bound=score(A,l)+l*delta/(2*N)
    assert Q(1052059,10**10)<bound<Q(1052060,10**10)
    return {'delta':str(delta),'lower_at_0.923':str(bound),'points':float(100*bound)}

def verify(folder,data):
    counts=price_sets(data)
    links={key:check_links(data,folder/key)for key,piece,q in SETTINGS}
    tables={key+'_'+piece:upper(links[key],folder/key,piece,q) for key,piece,q in SETTINGS}
    assert A==Q(N,M)<B<D<E<1
    assert 233-419*B==186-356*B
    assert score(D,1)==0 and score(D,0)<0 and score(E,1)<0
    assert score(A,LAMBDA)==0 and score(A,Q(9233,10000))>0
    assert score(Q(N,1130),Q(9233,10000))<0
    assert score(Q(N,1003),1)==Q(-7,32096)
    assert score(Q(N,1004),1)==Q(1,8032)
    return dict(counts=counts,witnesses=tables,srs=uniform())

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?',default=ROOT/'cap/cert')
    parser.add_argument('--out',type=Path)
    parser.add_argument('--raw',type=Path,help='Optional literal spreadsheet replay')
    opt=parser.parse_args()
    data=normalized()
    ans=verify(opt.folder,data)
    if opt.raw:
        # Reuse only the independent XML extraction, never the optimizer or its cuts.
        import importlib.util
        sys.path.insert(0,str(ROOT/'whole/code'))
        spec=importlib.util.spec_from_file_location('original_inputs',ROOT/'whole/code/verify.py')
        api=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(api)
        literal=api.original(opt.raw,api.read_data(ROOT/'whole/data/input.csv'))
        assert verify(opt.folder,literal['S'])==ans
        print('Literal decimal replay passed')
    if opt.out:opt.out.write_text(json.dumps(ans,sort_keys=True,indent=2)+'\n')
    print('PASS 7 tables, 4 pairs of whole permutations, common links at both ends of each segment')
    print('Maximum inclusion 88/115 at the mean-rule zero. Kept 1004 vs 1003:',Q(1,8032),Q(-7,32096))
    print('SRS lower bound at 92.30 percent in points',ans['srs']['points'])
