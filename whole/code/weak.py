"""Independent finite verification of the two-level reversal construction.
Check the matching across all blocks by pooled min-cost assignment.
"""
import itertools as it
from collections import Counter
from fractions import Fraction as F
import numpy as np
from scipy.optimize import linear_sum_assignment

def parts(n,start=1):
    if not n:yield ()
    for a in range(start,n+1):
        for rest in parts(n-a,a):yield (a,)+rest

def levels(s,G,low,changing):
    if changing=='X':
        return (s,G(G(s)),G(s)) if low==-1 else (s,G(s),s)
    return (G(G(s)),s,G(s)) if low==-1 else (G(s),s,G(s))

def test(p,i,j,klass,side):
    G,H=klass
    lowV,highV,oppV=levels(0,H,j,side)
    lowT,highT,oppT=levels(max(lowV,highV,oppV)+1,G,i,side)
    a,b,c,d=(lowT,lowV),(highT,highV),(lowT,highV),(highT,lowV)
    M=max(G(max(lowT,highT)),H(max(lowV,highV)))+1
    q=(oppT,oppV)
    flat=(M,M)
    X=[];Z=[];Y=[]
    for m in p:
        r,e=divmod(m,2)
        old=[c,d]*r+[b]*e
        new=[a]*r+[b]*(r+e)
        ts,vs=zip(*old)
        assert sorted(ts)==sorted(t for t,v in new)
        assert sorted(vs)==sorted(v for t,v in new)
        def sorted_ranks(w):
            return sorted(zip(sorted(ts),sorted(vs,reverse=w)))
        assert sorted(old)==sorted_ranks(True) and sorted(new)==sorted_ranks(False)
        X+=old;Z+=new;Y+=[q]*r+[flat]*(r+e)
    assert all(t>=v>=0 for t,v in X+Y+Z)
    def signs(x,y):
        if side=='Y':x,y=y,x
        return tuple(int(a>=fn(b))-int(b>=fn(a)) for a,b,fn in zip(x,y,(G,H)))
    assert signs(a,q)==(i,j) and signs(b,q)==(1,1)
    assert signs(c,q)==(i,1) and signs(d,q)==(1,j)
    assert len(set(signs(x,flat) for x in (a,b,c,d)))==1
    return [np.array([[signs(x,y)for y in Y]for x in w])+1 for w in (X,Z)]

def check():
    rules=[]
    for v in it.product(range(-1,2),repeat=9):
        a=np.array(v).reshape(3,3)
        if np.any(np.diff(a,axis=0)<0) or np.any(np.diff(a,axis=1)<0):continue
        d=np.minimum(a[:2,2,None],a[None,2,:2])-a[:2,:2]
        i,j=map(int,np.unravel_index(d.argmax(),d.shape))
        rules.append((a,int(d[i,j]),i-1,j-1))
    hist=Counter(d for a,d,i,j in rules)
    assert hist=={0:46,1:95,2:34}
    step=lambda x:x//2*2+2
    higher=lambda x:(x//3+1)*3
    affine=lambda x:max(F(11,10)*x,x+1)
    designs=0
    for n in range(1,9):
        for p in parts(n):
            for side,cls in it.product('XY',[(step,higher),(higher,affine),(affine,step)]):
                cache={(i,j):test(p,i,j,cls,side)for i,j in it.product([-1,0],repeat=2)}
                for rule,gap,i,j in rules:
                    def optimum(y):
                        matrix=rule[y[:,:,0],y[:,:,1]]
                        a,b=linear_sum_assignment(matrix)
                        return int(matrix[a,b].sum())
                    lo,hi=map(optimum,cache[i,j])
                    assert lo-hi==sum(v//2 for v in p)*gap
                designs+=1
    print('two-level check:',len(rules),'rules',designs,'designs',designs*len(rules),'equalities',dict(hist))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    check()
