"""The complete seven-record profile at a prescribed amount z, solver free."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb

T=(10,12,14)
V=(4,7,9)
U=(3,9,11,13)
W=(1,3,6,9)
prices=[
    ((-1,-1,-1),(-1,0,0),(2,1,1,0),(0,0,0,-1),0),
    ((0,0,0),(-1,-1,0),(1,0,0,0),(0,0,0,0),-1),
    ((0,1,1),(-1,0,0),(1,1,0,0),(0,0,-1,-2),0),
    ((-1,0,0),(-1,0,0),(2,1,0,0),(0,0,0,-1),1)]
def sign(a,b):
    assert max(a,b)<20 and a>=0 and b>=0
    return int(a-b>=2)-int(b-a>=2)
def scores(e):
    i,j,k,l=e
    s,t=sign(T[i],U[k]),sign(V[j],W[l])
    return min(s,t),s+t
def audit_prices():
    cells=Counter()
    for e in product(range(3),range(3),range(4),range(4)):
        i,j,k,l=e
        if T[i]<V[j] or U[k]<W[l]:continue
        c,s=scores(e)
        for index,(r,value)in enumerate(zip(prices,(c,c,s,s))):
            *vectors,coef=r
            low=sum(vec[pos]for vec,pos in zip(vectors,e))+coef*int((i,j)==(0,2))
            assert low<=value
            cells[index]+=1
    assert cells==Counter({i:126 for i in range(4)})
    assert [(4*(sum(x)+sum(v))+3*(sum(y)+sum(w)),p)for x,v,y,w,p in prices]==[
        (-7,0),(-5,-1),(1,0),(-2,1)]

def whole(perm,mat):
    assert sorted(perm)==[0,1,2]
    return Counter({(i,perm[i],k,(1,3,2,0)[k]):v for i,row in enumerate(mat)for k,v in enumerate(row)if v})
left=whole((1,0,2),((0,3,0,1),(1,0,3,0),(2,0,0,2)))
right=whole((2,0,1),((1,0,0,3),(1,0,3,0),(1,3,0,0)))
three=Counter({(0,1,1,3):1,(0,2,3,0):3,(1,0,2,2):3,
               (1,1,0,1):1,(2,0,0,1):1,(2,1,1,3):2,(2,2,0,1):1})
two=three.copy()
two.subtract([(0,2,3,0),(1,1,0,1)])
two.update([(0,1,3,0),(1,2,0,1)])
nodes={0:left,2:two,3:three,4:right}
def check(plan,z):
    assert all(w>=0 and T[i]>=V[j] and U[k]>=W[l] and (1,3,2,0)[k]==l
               for (i,j,k,l),w in plan.items())
    for axis,size in enumerate((3,3,4,4)):
        bins=Counter()
        for e,w in plan.items():bins[e[axis]]+=w
        assert bins==Counter({k:12//size for k in range(size)})
    assert sum(w for e,w in plan.items()if e[:2]==(0,2))==z
    c,s=(sum(w*scores(e)[k]for e,w in plan.items()) for k in [0,1])
    assert (c,s)==(max(-7,-5-z),max(1,z-2))
    return c,s

def at(z):
    lo=max(k for k in nodes if k<=z)
    hi=min(k for k in nodes if k>=z)
    if lo==hi:return nodes[lo]
    part=Q(z-lo,hi-lo)
    return {e:(1-part)*nodes[lo][e]+part*nodes[hi][e]for e in set(nodes[lo])|set(nodes[hi])}

def main():
    audit_prices()
    for z,p in nodes.items():print('Fixed amount',z,'achieves',check(p,z))
    lower,upper=Q(24454,24007),Q(457027,144489)
    assert 0<lower<2<3<upper<4
    assert (4-upper)/4==Q(120929,577956)
    grid={Q(a,b)for b in range(1,31)for a in range(4*b+1)}|{lower,upper}
    for z in grid:
        c,s=check(at(z),z)
        inner=24007*c+144489*s
        assert (inner<0)==(lower<z<upper)
        assert (inner==0)==(z in (lower,upper))
    print('PASS 504 cell inequalities, 4 attaining knots,',len(grid),'rational checks including the exact zeros')
    print('Strictly negative exactly for',lower,'< z <',upper,'at the balanced Statzer threshold')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main()
