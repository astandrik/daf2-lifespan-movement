"""First sign changes under bounded dating error on fixed lists.
Chronology, if required, is imposed at linkage before perturbing the dates.
The extreme shifts are feasible on all chronological rows.
"""
from fractions import Fraction as F
from pathlib import Path
import csv,sys,json
import numpy as np
from scalar import U,groups
from transport import Transport, score, linked
from replay import populations,save
from blocks import join

D=84*U
def selected(src):
    for tag,x,y in populations(src):
        cases={'O':['free','order','plate','rows'],'Opos':['free','order'],
               'S':['same','rows'],'SVhi':['same']}
        for mode in cases.get(tag,()):
            if mode=='plate':
                a,b=(join(g,mode) for g in groups(src,tag))
            else:
                a,b=linked(x,mode),linked(y,mode)
            yield tag,mode,np.array(a,np.int64),np.array(b,np.int64)

def perturb(x,y,sign,e):
    return np.maximum(0,84*x+sign*e),np.maximum(0,84*y-sign*e)

def critical(x,y,sign,tr):
    def solve(e):
        a,b=perturb(x,y,sign,e)
        return tr.solve(score(a,b,days=D))
    def prior(e):
        return solve(e)[0]*sign<0
    low,high=0,2*D
    assert prior(low)
    while prior(high):
        high*=2
        if high>128*D:
            raise ValueError('no sign switch by requested horizon')
    while high-low>1:
        mid=(low+high)//2
        if prior(mid):
            low=mid
        else:
            high=mid
    # All score transitions fall on the even subgrid. The first changed
    # point is either its exact threshold or the immediately following tick.
    root=high-high%2
    vals=[]
    witnesses={}
    for where,pt in zip(('left','at','right'),(root-1,root,root+1)):
        z,wit=solve(pt)
        vals.append(z)
        witnesses[where]=wit
    assert vals[0]*sign<0 and vals[2]*sign>=0 and vals[0]*sign<=vals[1]*sign<=vals[2]*sign
    return root,vals,witnesses

def run(src,binary,dest):
    path=dest/'stress'
    path.mkdir(exist_ok=True)
    lines=[]
    shifts=[]
    margins=[]
    with Transport(binary) as tr:
        for tag,mode,x,y in selected(src):
            direction=-1 if tag.startswith('O') else 1
            root,vals,w=critical(x,y,direction,tr)
            (path/(tag+'_'+mode+'.json')).write_text(json.dumps(w,separators=(',',':'))+'\n')
            lines.append([tag,mode,direction,root,F(root,D),F(24*root,D),*vals])
            print(tag,mode,round(24*root/D,8),*vals,flush=True)
            for h in (0,6,12,24):
                a,b=perturb(x,y,direction,D*h//24)
                val,_=tr.solve(score(a,b,days=D))
                shifts.append([tag,mode,h,val])
            for pct,days,strict in [(5,1,False),(10,1,False),(15,1,False),(20,1,False),
                                    (10,2,False),(10,3,False),(10,1,True)]:
                val,_=tr.solve(score(x,y,pct=pct,days=days*U,strict=strict))
                margins.append([tag,mode,pct,days,int(strict),val])
    save(dest,'limits.csv','study rule direction ticks days hours left at right',lines)
    save(dest,'hours.csv','study rule h B',shifts)
    save(dest,'rules.csv','study rule pct days strict B',margins)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
