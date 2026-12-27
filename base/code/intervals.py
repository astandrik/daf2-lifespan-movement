"""Additional sensitivity. Error windows are attached to individual date
entries and only latent dates must satisfy V<=T. A fractional LP is allowed.
No integrality assertion for the enlarged problem. Integer-verified witnesses.
"""
from bisect import bisect_right,bisect_left
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import json,sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
from scalar import U,included,groups

class System:
    def __init__(self,N):
        self.N=N
        self.lo=[];self.hi=[];self.c=[]
        self.rows=[];self.cols=[];self.val=[]
        self.nd=0
    def var(self,low=0,high=None,cost=0):
        if high is None:high=self.N
        assert 0<=low<=high<=self.N
        self.lo.append(low);self.hi.append(high);self.c.append(cost)
        return len(self.c)-1
    def equation(self,left,right):
        for terms,sign in [(left,1),(right,-1)]:
            self.rows.extend([self.nd]*len(terms))
            self.cols.extend(terms)
            self.val.extend([sign]*len(terms))
        self.nd+=1
    def matrix(self):
        return coo_matrix((np.array(self.val,dtype=np.int64),(self.rows,self.cols)),
                          shape=(self.nd,len(self.c))).tocsr()
    def validate(self,x,y,d,e):
        assert 1<=d<=10000 and 1<=e<=10000
        assert len(x)==len(self.c) and len(y)==self.nd
        assert all(type(n)==int and abs(n)<=10**12 for n in x+y)
        A=self.matrix()
        z,lam=np.asarray(x,dtype=np.int64),np.asarray(y,dtype=np.int64)
        lo=np.asarray(self.lo,np.int64)*d
        hi=np.asarray(self.hi,np.int64)*d
        assert np.all((z>=lo)&(z<=hi))
        assert not np.any(A@z)
        residual=e*np.asarray(self.c,np.int64)-A.T@lam
        assert np.all((residual<=0)|(z==lo)) and np.all((residual>=0)|(z==hi))
        value=sum(m*q for m,q in zip(x,self.c))
        bound=sum(int(r)*(a if r>0 else b) for a,b,r in zip(self.lo,self.hi,residual))
        assert value*e==bound*d
        return F(value,d*self.N)
    def solve(self):
        ans=linprog(self.c,A_eq=self.matrix(),b_eq=np.zeros(self.nd),
                    bounds=np.column_stack([self.lo,self.hi]),method='highs-ds')
        if not ans.success:raise ValueError(ans.message)
        def quantize(v):
            for d in (1,2,3,4,6,8,10,12,20,24,30,60,120,840,2520):
                if np.max(np.abs(np.rint(d*v)-d*v))<1e-5:
                    return np.rint(d*v).astype(np.int64).tolist(),d
            raise ValueError('fractional vector needs independent rationalization')
        x,d=quantize(ans.x)
        y,e=quantize(ans.eqlin.marginals)
        return self.validate(x,y,d,e),dict(x=x,y=y,d=d,e=e)

def build(left,right,err,day=U):
    # A grid consisting only of the lower endpoints in X and upper endpoints
    # in Y suffices. CDF bounds apply through the entire gap to the next grid point.
    total=lcm(len(left),len(right))
    lp=System(total)
    lp.lists=[]
    lp.heights=[]
    def side(x,lower):
        unit=total//len(x)
        L=[sorted(max(0,v-err) for v in c) for c in zip(*x)]
        H=[sorted(v+err for v in c) for c in zip(*x)]
        grid=sorted(set(sum(L if lower else H,[])))
        quantity=[[],[]]
        indices=[]
        last=[]
        for i,z in enumerate(grid):
            nxt=grid[i+1] if i+1<len(grid) else None
            # Prefix totals at date z, then total number of selected entries.
            tr=[]
            for k in (0,1):
                lo=bisect_left(H[k],nxt)*unit if nxt is not None else total
                hi=bisect_right(L[k],z)*unit
                tr.append(lp.var(lo,hi))
                quantity[k].append(lp.var())
                lp.equation([tr[k]],last[k:k+1]+[quantity[k][-1],lp.var()])
            s=lp.var(0 if nxt is not None else total,total)
            lp.equation([s],last[2:3]+[quantity[0][-1],quantity[1][-1]])
            lp.equation([tr[0],lp.var()],[s])
            lp.equation([s,lp.var()],[tr[1]])
            last=tr+[s]
            indices.append(tr)
        lp.lists.append((grid,quantity,indices))
        return grid,quantity
    X,u=side(left,True)
    Y,v=side(right,False)
    for k in (0,1):
        incoming=[[] for y in Y]
        ua=[]; va=[]
        for h,x in enumerate(X):
            points=[(0,1),(bisect_right(Y,min(x-day,10*x//11)),0),
                    (bisect_left(Y,max(x+day,(11*x+9)//10)),-1)]
            arcs=[]
            for j,price in points:
                if j<len(Y):
                    a=lp.var(cost=price);arcs.append(a);incoming[j].append(a)
            ua.append(lp.nd)
            lp.equation([u[k][h]],arcs)
        for j in range(len(Y)):
            va.append(lp.nd)
            if j+1<len(Y):
                a=lp.var()
                incoming[j+1].append(a)
                lp.equation(incoming[j],[v[k][j],a])
            else:
                lp.equation(incoming[j],[v[k][j]])
        lp.heights.append((ua,va))
    return lp

def run(table,target,hours):
    target.mkdir(parents=True,exist_ok=True)
    X,Y=[included(s) for s in groups(table,'O')]
    for hr in hours:
        # Hours can be rational. Multiply all entries by a common scale factor.
        err=F(str(hr))*U/24
        mult=err.denominator
        def scale(z):return [(t*mult,v*mult) for t,v in z]
        task=build(scale(X),scale(Y),err.numerator,U*mult)
        z,w=task.solve()
        print(hr,'rows',task.nd,'cols',len(task.c),'B',z,'pp',100*float(z),'grids',w['d'],w['e'],flush=True)
        (target/(str(hr).replace('/','_')+'.json')).write_text(json.dumps(
           dict(hours=str(hr),B=str(z),witness=w),separators=(',',':'))+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3:])
