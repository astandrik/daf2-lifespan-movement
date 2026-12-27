"""Exact primal-dual comparison for fixed pairs. Solver output always checked here."""
import math
import subprocess
from fractions import Fraction
from pathlib import Path
import numpy as np
from scalar import U

def linked(pairs,rule):
    if rule=='rows':
        return list(pairs)
    T,V=map(sorted,zip(*pairs))
    if rule=='same':
        v=V
    elif rule=='free':
        v=V[::-1]
    elif rule=='order':
        # Latest remaining feasible V for each increasing T.
        import bisect
        v=[]
        for t in T:
            j=bisect.bisect_right(V,t)-1
            if j<0:
                raise ValueError('chronology infeasible')
            v.append(V.pop(j))
    else:
        raise ValueError(rule)
    r=list(zip(T,v))
    assert rule=='free' or all(v<=t for t,v in r)
    return r

def score(X,Y,days=U,pct=10,which='TV',strict=False):
    def good(x,y):
        need=np.maximum((100+pct)*y,100*(y+days))
        return 100*x>need if strict else 100*x>=need
    a,b=np.asarray(X,dtype=np.int64),np.asarray(Y,dtype=np.int64)
    c=np.ones((len(a),len(b)),dtype=np.int8)
    for k,label in enumerate('TV'):
        if label in which:
            s=a[:,k,None]
            t=b[None,:,k]
            win,loss=good(s,t),good(t,s)
            assert not np.any(win & loss)
            c=np.minimum(c,win.astype(np.int8)-loss.astype(np.int8))
    return c

class Transport:
    def __init__(self,binary):
        self.binary=Path(binary).resolve()
    def __enter__(self):
        self.proc=subprocess.Popen([str(self.binary)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        return self
    def __exit__(self,kind,value,trace):
        self.proc.stdin.close()
        self.proc.stdout.close()
        status=self.proc.wait()
        if status!=0 and kind is None:
            raise RuntimeError('Solver stopped')
    def solve(self,cost,p=None,q=None,low=-1,high=1):
        n,m=cost.shape
        if p is None and q is None:
            total=math.lcm(n,m)
            p=[total//n]*n
            q=[total//m]*m
        else:
            p,q=list(map(int,p)),list(map(int,q))
            total=sum(p)
        assert len(p)==n and len(q)==m and total==sum(q)<=10**9 and min(p+q)>0
        assert 0<n<=4000 and 0<m<=4000 and -10**7<=low<=high<=10**7
        assert np.issubdtype(cost.dtype,np.signedinteger) and low<=cost.min()<=cost.max()<=high
        levels=[]
        if high-low<=9:
            identifiers=cost.astype('int64')-low
        else:
            vals=np.unique(cost)
            assert len(vals)<=10
            identifiers=np.searchsorted(vals,cost)
            levels=vals.tolist()+[high]*(10-len(vals))
        args=' '.join(str(v) for v in [n,m,low,high,*p,*q,*levels]).encode()
        self.proc.stdin.write(args+b'\n'+(identifiers+48).astype('uint8').tobytes()+b'\n')
        self.proc.stdin.flush()
        def read():
            line=self.proc.stdout.readline()
            if not line:
                raise RuntimeError('no response from solver')
            return np.array(list(map(int,line.split())),dtype=np.int64)
        u,v,plan=read(),read(),read().reshape(-1,3)
        i,j,z=plan.T
        assert u.shape==(n,) and v.shape==(m,) and u.max()==high
        assert np.all(z>0) and np.all((0<=i)&(i<n)&(0<=j)&(j<m))
        r=np.zeros(n,np.int64)
        s=np.zeros(m,np.int64)
        np.add.at(r,i,z)
        np.add.at(s,j,z)
        assert np.array_equal(r,p) and np.array_equal(s,q)
        assert np.all(u[:,None]+v<=cost)
        value=int(z@cost[i,j].astype('int64'))
        assert value==int(r@u+s@v)
        assert np.all(u[i]+v[j]==cost[i,j])
        return Fraction(value,total),dict(total=total,u=u.tolist(),v=v.tolist(),plan=plan.tolist())

def rectangles(X,Y,witness,days=U,pct=10):
    # Extract dual corners from any normalized optimal integer witness.
    u=witness['u']
    a=[min(x[k] for x,h in zip(X,u) if h>=0) for k in range(2)]
    b=[min(x[k] for x,h in zip(X,u) if h==1) for k in range(2)]
    def g(x):return max(100*(x+days),(100+pct)*x)
    def ge(x,t):return all(s>=z for s,z in zip(x,t))
    def h(y,t):return all(100*s<g(z) for s,z in zip(y,t))
    def j(y):return h(y,a) and all(g(s)<=100*z for s,z in zip(y,b))
    A,B=[sum(ge(x,t) for x in X) for t in (a,b)]
    J,H=sum(map(j,Y)),sum(h(y,b) for y in Y)
    return Fraction(A+B,len(X))+Fraction(J+H,len(Y))-3, [*a,*b,A,B,J,H]
