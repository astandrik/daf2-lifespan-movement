"""Four-marginal LP. Nine sign pairs, common quantiles within each category.
verify_profile.py checks primal plans against the separately tabulated
bounds. verify.R checks the lower certificates and those plans together.
"""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import lcm
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
import sys,time
from scalar import U,groups,included

categories=list(product((-1,0,1),repeat=2))
def pack(x,y):
    counts=[Counter(col) for arm in (x,y) for col in zip(*arm)]
    values=[sorted(c) for c in counts]
    total=lcm(len(x),len(y))
    amt=[[c[k]*total//sum(c.values()) for k in z]for c,z in zip(counts,values)]
    return values,amt,total

class Problem:
    def __init__(self,x,y,days=U):
        values,weights,N=pack(x,y)
        self.values,self.weights,self.N=values,weights,N
        self.inds=[]
        edges=set()
        tot=[np.cumsum(a).tolist() for a in weights]
        bounds=[(0,0)]
        def var():
            bounds.append((0,None))
            return len(bounds)-1
        for a,b in categories:
            M=var()
            places=[[var() for _ in cap[:-1]]+[M] for cap in tot]
            self.inds.append(places)
            def require(low,high):
                if low!=0 and low!=high:edges.add((low,high))
            for p in places:
                for i,j in zip(p,p[1:]):require(i,j)
            def upper(i,j,cut):
                # Date i must fit below the upper limit indexed by date j.
                js=places[j]
                for s,z in enumerate(values[j]):
                    e=bisect_right(values[i],cut(z))
                    limit=places[i][e-1] if e else 0
                    if s==len(js)-1 or bisect_right(values[i],cut(values[j][s+1]))!=e:
                        require(js[s],limit)
            for T,V in ((0,1),(2,3)):
                upper(V,T,lambda z:z)
            for X,Y,g in ((0,2,a),(1,3,b)):
                # A sign cap says either Y >= G(X), X < G(Y), or nothing.
                # An exact sign also imposes the cap for the reversed sign.
                def capped(i,j,sign):
                    if sign==-1:upper(i,j,lambda z:min(z-days,(10*z)//11))
                    elif sign==0:upper(i,j,lambda z:max(z+days,(11*z+9)//10)-1)
                capped(X,Y,g)
                capped(Y,X,-g)
        self.bounds=bounds
        self.edges=sorted(edges)
        cols=np.array(self.edges).ravel()
        rows=np.repeat(np.arange(len(edges)),2)
        self.U=coo_matrix((np.tile([1,-1],len(edges)),(rows,cols)),
                          shape=(len(edges),len(bounds))).tocsr()
        self.eq=[[(k,j) for j in range(len(values[k])-1)] for k in range(4)]
        coords=[t for group in self.eq for t in group]+[(0,len(values[0])-1)]
        self.coords=coords
        targets=[tot[k][j] for k,j in coords]
        ycols=[s[k][j] for k,j in coords for s in self.inds]
        self.b=np.array(targets)
        self.A=coo_matrix((np.ones(len(ycols)),(np.repeat(np.arange(len(coords)),9),ycols)),
                         shape=(len(coords),len(bounds))).tocsr()
    def solve(self,t,method='highs-ipm'):
        p,q=t.numerator,t.denominator
        c=np.zeros(len(self.bounds),np.int64)
        for (a,b),inds in zip(categories,self.inds):
            c[inds[0][-1]]=2*q*min(a,b)+p*abs(a-b)
        start=time.monotonic()
        r=linprog(c,A_ub=self.U,b_ub=np.zeros(len(self.edges)),A_eq=self.A,b_eq=self.b,
                  bounds=self.bounds,method=method,options={'time_limit':180,'presolve':True})
        print('profile',t,len(c),len(self.edges),r.status,round(time.monotonic()-start,2),
              'iters',r.nit,'reported',r.fun,flush=True)
        if not r.success:raise RuntimeError(r.message)
        return r,c
    def decode(self,r,c):
        def rational(v):
            for d in [1,2,3,4,5,6,8,10,12,24,30,60,120,720,2520]:
                if abs(d*v-np.rint(d*v)).max()<2e-5:
                    return np.rint(d*v).astype(np.int64),d
            raise ValueError('nontrivial denominator',np.unique(np.round(v-np.floor(v),5))[:36])
        x,d=rational(r.x)
        assert np.array_equal(self.A@x,d*self.b)
        assert np.all(self.U@x<=0) and np.all(x>=0) and x[0]==0
        block=[[np.diff(x[[0]+line]).tolist() for line in idx] for idx in self.inds]
        offset=sum(min(a,b)*sum(z[0]) for (a,b),z in zip(categories,block))
        half=sum(abs(a-b)*sum(z[0]) for (a,b),z in zip(categories,block))
        assert sum(sum(z[0])for z in block)==d*self.N
        return (F(offset,d*self.N),F(half,2*d*self.N)),block,d

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    x,y=map(included,groups(sys.argv[1],'S'))
    case=Problem(x,y)
    z,c=case.solve(F(sys.argv[2]),sys.argv[3])
    print(case.decode(z,c)[0])
