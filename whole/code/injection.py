"""Optional recovery of the two S injections using sign-class prefix counts.

The feasibility solver is only a source of candidate witnesses. The original
integer comparisons, dates and four lower counts are checked in verify.py.
"""
from bisect import bisect_right
from collections import defaultdict, deque
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, vstack
from scipy.optimize import linprog, milp, LinearConstraint, Bounds
from case import extract, sign
from export import materialize


def differences(edges, width):
    n=len(edges)
    i=np.repeat(np.arange(n),2)
    j=np.array(edges,dtype=int).ravel()
    return coo_matrix((np.tile([1,-1],n),(i,j)),shape=(n,width)).tocsr()


class Profile:
    def __init__(self,x,y):
        z=[sorted(z) for w in (x,y) for z in zip(*[p[:2] for p in w])]
        vals=[sorted(set(e)) for e in z]
        self.vals=vals
        # The tenth class holds unselected controls with their chronology intact.
        self.signs=list(product([-1,0,1],repeat=2))+[(2,2)]
        self.idx=[]
        self.bounds=[(0,0)]
        edges=set()

        def new():
            self.bounds.append((0,None))
            return len(self.bounds)-1

        def edge(x,y):
            if x!=0 and x!=y:
                edges.add((x,y))

        for j,(a,b) in enumerate(self.signs):
            size=new()
            by=[[new() for _ in v[:-1]]+[size]
                if j<9 or k>=2 else [0]*len(v) for k,v in enumerate(vals)]
            self.idx.append(by)
            for lv in by:
                for first,second in zip(lv,lv[1:]):
                    edge(first,second)

            def require(i,k,cut):
                # For given column k enforce an upper limit on coordinate i.
                limits=[bisect_right(vals[i],cut(s)) for s in vals[k]]
                for h,t in enumerate(limits):
                    if h+1==len(limits) or t!=limits[h+1]:
                        edge(by[k][h],by[i][t-1] if t else 0)

            if j<9:
                require(1,0,lambda w:w)
            require(3,2,lambda w:w)
            if j==9:
                continue

            def cap(i,k,g):
                if g==-1:
                    require(i,k,lambda u:min(u-10**6,10*u//11))
                if g==0:
                    require(i,k,lambda u:max(u+10**6,(11*u+9)//10)-1)

            for i,g in enumerate([a,b]):
                cap(i,2+i,g)
                cap(2+i,i,-g)

        self.edges=sorted(edges)
        self.B=differences(self.edges,len(self.bounds))
        coords=[(k,j) for k,v in enumerate(vals) for j in range(len(v))
                if j<len(v)-1 or k%2==0]
        self.b=np.array([bisect_right(z[k],vals[k][j]) for k,j in coords])
        rows=[];cols=[]
        for h,(k,j) in enumerate(coords):
            for g in self.idx:
                if g[k][j]>0:
                    rows.append(h)
                    cols.append(g[k][j])
        self.A=coo_matrix((np.ones(len(rows)),(rows,cols)),
                          shape=(len(coords),len(self.bounds))).tocsr()

    def recover(self,alpha,lock):
        c=np.zeros(len(self.bounds),np.int64)
        for idx,lab in zip(self.idx[:-1],self.signs[:-1]):
            c[idx[0][-1]]=alpha*min(lab)+sum(lab)
        # These costs come from the elementary lower certificates on the S lists.
        target=-511*alpha-160
        r=linprog(c,A_ub=self.B,b_ub=np.zeros(len(self.edges)),A_eq=self.A,b_eq=self.b,
                  bounds=self.bounds,method='highs-ipm',options={'time_limit':240})
        if not r.success or abs(r.fun-target)>1e-6:
            raise RuntimeError('no candidate on the required face')
        x=r.x.copy()
        rounded=np.abs(x-x.round())<1e-7
        x[rounded]=x[rounded].round()
        E=vstack([self.A,csr_matrix(c[None,:])],format='csr')
        rhs=np.r_[self.b,target]
        # Narrow the candidate search. Failure in this neighborhood says
        # nothing about feasibility without these additional constraints.
        if lock:
            same=[]
            for i in range(4):
                series=[g[i] for g in self.idx if g[i][0]]
                a=np.stack([np.diff(x[[0]+s]) for s in series])
                ints=np.max(abs(a-a.round()),axis=0)<1e-5
                for s in series:
                    for h,l in enumerate(s):
                        if ints[h]:
                            same.append((l,s[h-1] if h else 0))
            M=differences(same,len(x))
            E=vstack([E,M],format='csr')
            rhs=np.r_[rhs,(M@x).round()]
        delta=2 if lock else 0
        low=np.maximum(0,np.floor(x)-delta)
        high=np.ceil(x)+delta
        high[0]=0
        lo=np.where(r.ineqlin.marginals < -1e-7,0,-np.inf)
        answer=milp(np.zeros(len(x)),integrality=1,bounds=Bounds(low,high),
                    constraints=[LinearConstraint(E,rhs,rhs),LinearConstraint(self.B,lo,0)],
                    options={'time_limit':60,'node_limit':200,'presolve':True})
        if answer.x is None:
            raise RuntimeError('candidate not found; replay the supplied certificate')
        z=np.rint(answer.x).astype(np.int64)
        assert z[0]==0 and np.array_equal(E@z,rhs) and z.min()>=0 and (self.B@z).max()<=0
        return z


def unpack(x,y,profile,z,filename):
    # Select the original line labels in order among equal dates. Quantiles
    # are integer lists, so every original position is consumed once.
    bins=[defaultdict(deque) for _ in range(4)]
    for k,g in enumerate((x,x,y,y)):
        for i,q in enumerate(g):
            bins[k][q[k%2]].append(i)
    p=[-1]*len(x);q=[-1]*len(y)
    pairs=[]
    for lab,sets in zip(profile.signs,profile.idx):
        cols=[np.repeat(val,np.diff(z[[0]+col])) for col,val in zip(sets,profile.vals)]
        if lab==(2,2):
            for u,v in zip(*cols[2:],strict=True):
                i=bins[2][u].popleft();j=bins[3][v].popleft()
                assert u>=v
                q[i]=j
            continue
        for row in zip(*cols,strict=True):
            i,j,k,l=[g[v].popleft() for g,v in zip(bins,row)]
            assert row[0]>=row[1] and row[2]>=row[3]
            assert (sign(row[0],row[2]),sign(row[1],row[3]))==lab
            p[i]=j;q[k]=l
            pairs.append((i,k,1))
    assert sorted(p)==list(range(len(x))) and sorted(q)==list(range(len(y)))
    assert all(not d for bt in bins for d in bt.values())
    with filename.open('w') as fo:
        print(0,file=fo);print(*p,file=fo);print(*q,file=fo)
        for i,k,w in sorted(pairs):
            print(i,k,w,file=fo)


def run(source,out,work):
    x,y=extract(source,'S')
    profile=Profile(x,y)
    for a,key in [(1,'S_inject'),(2,'S_inject_alt')]:
        z=profile.recover(a,lock=(a==1))
        trace=work/(key+'.txt')
        unpack(x,y,profile,z,trace)
        materialize(source,trace,out,key)
        print(key,'integer candidate created',flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
