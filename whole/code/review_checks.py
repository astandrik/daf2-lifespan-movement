"""Recheck stronger claims in the independent follow-up, using the displayed data.
Run on the supplied S_full schedule. The exchange of two rounds is specific to it.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import gzip,csv,json,sys
from verify import values,read_data,link
from counterexample import X,V,Y,W,point,valid,cost

fixed_control={(0,1,1,3):1,(0,2,3,0):3,(1,0,2,2):3,
               (1,1,0,1):1,(2,0,0,1):1,(2,1,1,3):2,(2,2,0,1):1}

def gap():
    assert point(fixed_control)==(-7,1)
    assert sum(m for (i,j,k,l),m in fixed_control.items()if i==0 and j==2)==3
    assert all((1,3,2,0)[k]==l for i,j,k,l in fixed_control)
    def transformed(z,death):
        return F(6*z-(0 if death else 1),10)
    items=0
    for i,j,k,l in product(range(3),range(3),range(4),range(4)):
        a,b,c,d=[transformed(z,r) for z,r in zip((X[i],V[j],Y[k],W[l]),(1,0,1,0))]
        assert min(a,b,c,d)>0 and max(a,b,c,d)<10
        assert a!=b and c!=d and (a>b and c>d)==valid(i,j,k,l)
        assert abs(a-c)!=1 and abs(b-d)!=1
        s,t,h=values((a*10**6,b*10**6),(c*10**6,d*10**6))
        assert (h,s+t)==cost(i,j,k,l)
        items+=1
    print('Counterexample: fixed control, 7 cells, interior variant',items,'tuples verified.')

def shift(folder,dat):
    d=folder/'S_full'
    with gzip.open(d/'rounds.csv.gz','rt')as f:
        it=csv.reader(f)
        xs=list(map(int,next(it)[1:]))
        schedule=[list(map(int,r[1:])) for r in it]
    j=xs.index(5533)
    assert (schedule[0][j],schedule[22][j])==(354,562)
    links=link(dat,d)
    def report():
        cnt=Counter()
        nums=[];cs=[]
        for s in schedule:
            assert len(set(s))==len(s)==len(xs)==768
            cnt.update(zip(xs,s))
            terms=[values(links['X'][p],links['Y'][q])for p,q in zip(xs,s)]
            t,v,c=map(sum,zip(*terms))
            assert c<=-113
            nums.append(24007*c+144489*(t+v))
            cs.append(c)
        assert sum(nums)==0 and 0 not in nums
        return (sum(a<0 for a in nums),sum(a>0 for a in nums)),cnt,nums,min(cs),max(cs)
    a,r,m,l,u=report()
    assert (a,m[0],m[22],l,u)==((182,195),-525341,1449044,-398,-369)
    schedule[0][j],schedule[22][j]=schedule[22][j],schedule[0][j]
    b,t,n,_,_=report()
    assert (b,n[0],n[22])==((181,196),100629,823074)
    assert r==t
    print('Same comparison matrix and same root. Changes in (negative,positive) round counts',a,b)

def common(folder,dat):
    q=folder/'recorded'
    prices=[json.loads((q/(k+'.json')).read_text())for k in ('min','mean')]
    x=dat['X'][5845]
    for j,y in dat['Y'].items():
        a,b,c=values(x,y)
        deficit=[v-p['X']['5845']-p['Y'][str(j)] for v,p in zip([c,a+b],prices)]
        assert min(deficit)>=0 and max(deficit)>0
    with (q/'mean.csv').open()as f:
        c=sum(values(dat['X'][int(r['X_line'])],dat['Y'][int(r['Y_line'])])[2]for r in csv.DictReader(f))
    assert c==-196
    print('Recorded injections: X source row 5845 has no simultaneously tight edge.')
    print('Mean-optimal plan has integer minimum-rule total',c)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    d=Path(sys.argv[1])
    dat=read_data(Path(sys.argv[2]))['S']
    gap();shift(d,dat);common(d,dat)
