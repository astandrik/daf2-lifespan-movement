"""Data and lower certificates. Each coordinate list contains original row labels."""
from pathlib import Path
import csv
from bisect import bisect_right

DAY=10**6
def sign(t,u):
    return int(t-u>=DAY and 10*t>=11*u)-int(u-t>=DAY and 10*u>=11*t)
def before(t,u):
    return t-u<DAY or 10*t<11*u

def extract(src,study):
    with Path(src).open() as fh:
        dat=[r for r in csv.DictReader(fh) if r['archive']==study and r['flagged']=='0' and int(r['V'])>=0]
    return [sorted((int(r['T']),int(r['V']),int(r['line'])) for r in dat if r['arm']==a)
            for a in ('X','Y')]

def backward(g):
    rem=sorted((v,k) for k,(_,v,_) in enumerate(g))
    out=[]
    for t,_,_ in g:
        j=bisect_right(rem,(t,len(g)))-1
        if j<0:raise ValueError('infeasible order')
        out.append(rem.pop(j)[1])
    return out

def load_pair(g,p):
    assert sorted(p)==list(range(len(g)))
    out=[(g[i][0],g[j][1])for i,j in enumerate(p)]
    assert all(t>=v>=0 for t,v in out)
    return out

# Scalar and joint cuts in original T,V axes.
CORNERS={
    'S':((32824120,25407454),(39664641,30682789),
         (31331308,30682789),(39664641,38331308)),
    'O':((8812500,6187520),(10812510,8187490),
         (8812500,6437480),(10812510,8395880))}

CORNERS['SI']=((32824120,26974456),(39664641,32636620),
               (31365845,30682789),(39664641,38331308))
CORNERS['OI']=((8812500,6270810),(10812510,8229210),
               (8812500,6437480),(10812510,8437470))

def price(x,key,isX):
    a,b,A,B=CORNERS[key]
    if isX:
        u=[int(t>=a[k])+int(t>=b[k])-1 for k,t in enumerate(x)]
        c=int(all(s>=t for s,t in zip(x,A)))+int(all(s>=t for s,t in zip(x,B)))-1
    else:
        def fee(z,r,s):
            return int(before(z,r) and not before(s,z))+int(before(z,s))-2
        u=[fee(t,a[k],b[k]) for k,t in enumerate(x)]
        c=int(all(before(z,r) and not before(s,z) for z,r,s in zip(x,A,B)))
        c+=int(all(before(z,s) for z,s in zip(x,B)))-2
    return (*u,c)

def labels(g,p,study,isX):
    vals=load_pair(g,p)
    return [(*x,*price(x,study,isX)) for x in vals]
