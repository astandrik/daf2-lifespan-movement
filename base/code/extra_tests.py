"""Finite stress tests for simultaneous attainment and dual corners."""
import itertools as it
from fractions import Fraction as F
import json,sys
from pathlib import Path
import numpy as np
from transport import Transport
from scipy.optimize import linear_sum_assignment

def trial(n):
    perms=list(it.permutations(range(n)))
    def values(m):
        options=[]
        for p in perms:
            r=[m[n*i+p[i]] for i in range(n)]
            options.append((sum(r),-r.count(-1)))
        return options
    checks=0
    conflicts=0
    for m in it.product((-1,0,1),repeat=n*n):
        a=values(m)
        best=min(a)
        # Among minima, lexicographic choice must achieve the maximal loss count.
        assert best[1]==min(x[1] for x in a)
        minwins=min(x[0]-x[1] for x in a)
        conflicts+=int(minwins<best[0]-best[1])
        checks+=1
    return dict(n=n,tables=checks,incompatibleSeparateWinsAndLosses=conflicts)
def both():
    # A first-arm permutation and a second-arm permutation for endpoint 2,
    # and one cross-arm permutation suffice for all joint integer plans.
    tables=list(it.product((-1,0,1),repeat=4))
    perms=[(0,1),(1,0)]
    def objective(a,b,c,p,q):
        pairs=[(a[i*2+c[i]],b[p[i]*2+q[c[i]]]) for i in range(2)]
        return sum(min(i,j) for i,j in pairs),sum(i+j for i,j in pairs)
    count=0
    for a,b in it.product(tables,repeat=2):
        vals=[objective(a,b,*p) for p in it.product(perms,repeat=3)]
        assert tuple(map(min,zip(*vals))) in vals
        count+=1
    return count
def prices(exe):
    rng=np.random.default_rng(208674)
    with Transport(exe) as tr:
        for i in range(150):
            n,m=map(int,rng.integers(2,7,size=2))
            a,b=rng.integers(-1,2,size=(2,n,m))
            p,q=sorted(map(int,rng.integers(1,900_000,size=2)))
            price=2*q*np.minimum(a,b)+p*np.abs(a-b)
            z,_=tr.solve(price,low=-2*q,high=2*q)
            rep=np.repeat(np.repeat(price,m,axis=0),n,axis=1)
            ans=linear_sum_assignment(rep)
            assert z==F(int(rep[ans].sum()),m*n)
    return 150
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    result=dict(single=[trial(n) for n in (1,2,3)],joint=both(),weighted=prices(sys.argv[1]))
    print(result)
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
