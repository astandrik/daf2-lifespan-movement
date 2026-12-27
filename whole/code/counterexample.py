"""Exact seven-record obstruction. No solver, random numbers or data files."""
from fractions import Fraction as F
from itertools import product,permutations
from collections import Counter
import sys,json
from pathlib import Path

# Dates are in HALF DAYS. All are below ten days, so one day binds.
X=(10,12,14)
V=(4,7,9)
Y=(3,9,11,13)
W=(1,3,6,9)

def score(a,b):
    return int(a>=b+2 and 10*a>=11*b)-int(b>=a+2 and 10*b>=11*a)

def valid(i,j,k,l):
    return X[i]>=V[j] and Y[k]>=W[l]

def cost(i,j,k,l):
    a,b=score(X[i],Y[k]),score(V[j],W[l])
    return min(a,b),a+b

# Tuple prices for C, S and two inequalities on C+2S.
# The additional term multiplies the incidence of (T_X,V_X)=(5,4.5).
prices=[
 ((-1,-1,-1),(-1,0,0),(2,1,1,0),(0,0,0,-1),0),
 ((0,1,1),(-1,0,0),(1,1,0,0),(0,0,-1,-2),0),
 ((-1,1,1),(-2,0,1),(3,2,0,0),(0,0,-2,-4),-1),
 ((-2,0,0),(-3,0,0),(6,3,1,0),(-1,-1,-1,-4),2)]

def price_checks():
    n=0
    assert [4*(sum(x)+sum(v))+3*(sum(y)+sum(w)) for x,v,y,w,p in prices]==[-7,1,-3,-11]
    for i,j,k,l in product(range(3),range(3),range(4),range(4)):
        if not valid(i,j,k,l): continue
        c,s=cost(i,j,k,l)
        for h,(x,v,y,w,p) in zip([c,s,c+2*s,c+2*s],prices):
            assert x[i]+v[j]+y[k]+w[l]+p*int(i==0 and j==2)<=h
            n+=1
    assert n==4*126
    return n

def point(plan):
    assert all(valid(*a) and weight>0 for a,weight in plan.items())
    for k in range(4):
        counts=Counter()
        for row,w in plan.items():counts[row[k]]+=w
        assert counts==Counter(dict.fromkeys(range(3 if k<2 else 4),4 if k<2 else 3))
    return tuple(sum(cost(*a)[k]*w for a,w in plan.items()) for k in range(2))

free={(0,1,1,3):1,(0,2,3,0):2,(0,2,3,1):1,(1,0,0,1):1,(1,0,2,2):2,
      (1,1,2,2):1,(2,0,0,1):1,(2,1,1,3):2,(2,2,0,0):1}

def order_plan(v,mat):
    y=(1,3,2,0)
    return {(i,v[i],k,y[k]):w for i,row in enumerate(mat) for k,w in enumerate(row) if w}

early=order_plan((2,0,1),((1,0,0,3),(1,0,3,0),(1,3,0,0)))
late=order_plan((1,0,2),((0,3,0,1),(1,0,3,0),(2,0,0,2)))

def exhaustive():
    # Enumerate all integer transport tables of row sums 4 and column sums 3.
    row=[a for a in product(range(4),repeat=4) if sum(a)==4]
    tables=[]
    for a,b in product(row,repeat=2):
        c=tuple(3-x-y for x,y in zip(a,b))
        if min(c)>=0:tables.append((a,b,c))
    pairs=0;points=set()
    for s,t in product(permutations(range(3)),permutations(range(4))):
        if not all(Y[k]>=W[t[k]] for k in range(4)): continue
        pairs+=1
        matrix=[cost(i,s[i],k,t[k])for i,k in product(range(3),range(4))]
        for m in tables:
            flat=m[0]+m[1]+m[2]
            c,r=[sum(z[k]*x for z,x in zip(matrix,flat)) for k in (0,1)]
            points.add((c,r))
            assert c>=-7 and r>=1 and c+2*r>=-3
    assert pairs==72 and {(-7,2),(-5,1)}<=points
    return len(tables),pairs,len(points)

def run():
    checks=price_checks()
    p=list(map(point,(free,early,late)))
    assert p==[(-7,1),(-7,2),(-5,1)]
    assert sum(w for (i,j,k,l),w in free.items() if i==0 and j==2)==3
    def value(k,t):return ((1-t)*k[0]+t*F(k[1],2))/12
    assert value(p[0],F(14,15))==0 and value(p[2],F(10,11))==0
    assert value(p[1],F(4,5))==value(p[2],F(4,5))
    exact=F(288978,312985)
    a=value(p[0],exact);b=min(value(w,exact) for w in p[1:])
    assert a<0<b
    n,m,r=exhaustive()
    data=dict(valid_tuples=checks//4,dual_tests=checks,internal_pairs=m,integer_tables=n,
              objectives=m*n,distinct_totals=r,optima=p,fractional_zero='14/15',whole_zero='10/11',
              at_S_zero=[str(a),str(b)])
    print(data)
    return data
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    out=run()
    if len(sys.argv)>1:Path(sys.argv[1]).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
