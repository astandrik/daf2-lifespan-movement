"""Check latent sensitivities outside the CDF formulation.
Lower bound: two date-assignment duals plus a check on endpoint costs.
Upper bound: actual legal latent links and a weighted cross-arm plan.
"""
from collections import Counter
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.optimize import linprog
from scalar import U,groups,included
from transport import score,Transport
from intervals import build
import json,sys

def table_dual(a):
    n=len(a)
    ii,jj=linear_sum_assignment(a)
    assert np.array_equal(ii,np.arange(n))
    alpha=np.zeros(n,np.int64)
    for _ in range(n+1):
        beta=np.empty(n,np.int64)
        beta[jj]=a[ii,jj]-alpha
        alt=(a-beta[None,:]).min(axis=1)
        if np.array_equal(alt,alpha):
            break
        alpha=alt
    assert np.all(alpha[:,None]+beta[None,:]<=a)
    assert (alpha.sum()+beta.sum())==a[ii,jj].sum()
    return alpha,beta

def endpoints(rows,err,first):
    t,v=map(np.array,zip(*rows))
    ok=v[None,:]<=t[:,None]+2*err
    # Least feasible dates in X and greatest feasible dates in Y.
    if first:
        T=np.maximum(0,np.maximum(t[:,None],v[None,:])-err)
        V=np.broadcast_to(np.maximum(0,v-err)[None,:],T.shape)
    else:
        V=np.minimum(t[:,None],v[None,:])+err
        T=np.broadcast_to((t+err)[:,None],V.shape)
    return T,V,ok

def upper_links(lp,solution,xy,d,raw,err):
    grid,exits,indices=lp.lists[xy]
    f=np.asarray(solution,np.int64)
    cumulative=f[np.array(indices)]
    amounts=np.diff(cumulative,axis=0,prepend=np.zeros((1,2),np.int64)).T
    used=f[np.asarray(exits)]
    assert np.all(used<=amounts)
    z=np.array(grid)
    count=lp.N*d
    for coord in (0,1):
        targets=np.repeat(z,amounts[coord])
        originals=np.repeat(np.sort(np.array(raw)[:,coord]),count//len(raw))
        assert len(targets)==len(originals)==count
        assert np.all(targets>=0) and np.all(np.abs(targets-originals)<=err)
    # Couple according to selected T or selected V by an ordered queue.
    def combine(t,v):
        p,q=0,0
        while p<len(t) and q<len(v):
            r=min(t[p],v[q])
            if r:
                assert grid[q]<=grid[p]
                yield (grid[p],grid[q]),int(r)
            t[p]-=r;v[q]-=r
            if not t[p]:p+=1
            if not v[q]:q+=1
        assert sum(t)==sum(v)==0
    res=Counter()
    for a,b in [(used[0],amounts[1]-used[1]),(amounts[0]-used[0],used[1])]:
        for pair,r in combine(a.tolist(),b.tolist()):
            res[pair]+=r
    assert sum(res.values())==count
    return list(res),list(res.values())

def independent(lp,z,w,raw,err,D,tr):
    cost=0
    height=[]
    for arm in (0,1):
        h=np.array([[(-1 if arm==0 else 1)*w['y'][j] for j in pair[arm]] for pair in lp.heights])
        height.append(h)
        ts,vs,ok=endpoints(raw[arm],err,arm==0)
        grid=np.asarray(lp.lists[arm][0])
        nt=np.searchsorted(grid,ts)
        nv=np.searchsorted(grid,vs)
        assert np.array_equal(grid[nt],ts) and np.array_equal(grid[nv],vs)
        m=np.minimum(h[0,nt],h[1,nv])
        M=int(max(abs(m.min()),abs(m.max())))+1
        a,b=table_dual(np.where(ok,m,(2*len(m)+1)*M))
        assert np.all((a[:,None]+b[None,:])[ok]<=m[ok])
        cost+=F(int(a.sum()+b.sum()),len(a)*w['e'])
    # For any four indices, the sum of date potentials is bounded by
    # both cross prices. Check one reduced matrix per component.
    X,Y=(np.asarray(s[0]) for s in lp.lists)
    c=score(np.stack([X,X],axis=1),np.stack([Y,Y],axis=1),days=D,which='T')
    for k in (0,1):
        assert np.all(height[0][k,:,None]+height[1][k,None,:]<=w['e']*c.astype(np.int64))
    assert z==cost
    a,p=upper_links(lp,w['x'],0,w['d'],raw[0],err)
    b,q=upper_links(lp,w['x'],1,w['d'],raw[1],err)
    assert max(len(a),len(b))<=4000
    val,plan=tr.solve(score(a,b,days=D),p,q)
    assert z==val
    return len(a),len(b)

def brute(X,Y,e,D):
    # Independent small original LP. No CDF constraints or aggregated dates.
    n,m=len(X),len(Y)
    def direct(records,left):
        parts=[]
        for i,(t,_) in enumerate(records):
            for j,(_,v) in enumerate(records):
                if v-e>t+e:continue
                viable=[(a,b) for a in range(max(0,t-e),t+e+1)
                          for b in range(max(0,v-e),v+e+1) if a>=b]
                assert viable
                parts.append((i,j,(min if left else max)(viable)))
        return parts
    cols=[];costs=[]
    for i,j,x in direct(X,True):
        for k,l,y in direct(Y,False):
            col=np.zeros(2*(n+m))
            col[[i,n+j,2*n+k,2*n+m+l]]=1
            cols.append(col)
            def win(a,b):return int(a-b>=D and 10*a>=11*b)
            costs.append(min(win(u,v)-win(v,u) for u,v in zip(x,y)))
    tot=lcm(n,m)
    res=linprog(costs,A_eq=np.stack(cols,axis=1),b_eq=[tot//n]*(2*n)+[tot//m]*(2*m),
                method='highs-ds')
    assert res.success
    return res.fun/tot

def run(table,folder,binary):
    rng=np.random.default_rng(170581)
    for h in range(72):
        n,m=map(int,rng.integers(2,6,size=2))
        def sample(d):
            return [tuple(sorted(map(int,z),reverse=True)) for z in rng.integers(0,24,size=(d,2))]
        x,y=sample(n),sample(m)
        e=h%4
        z,_=build(x,y,e,2).solve()
        assert abs(float(z)-brute(x,y,e,2))<1e-8
    print('Small unrestricted four-list LPs: 72')
    arms=[included(g)for g in groups(table,'O')]
    with Transport(binary) as tr:
        for name in ('0','6','12','left','at','right'):
            record=json.loads((folder/(name+'.json')).read_text())
            error=F(record['hours'])*U/24
            scale=error.denominator
            raw=[[(a*scale,b*scale)for a,b in g] for g in arms]
            err=error.numerator
            unit=U*scale
            lp=build(*raw,err,unit)
            z=lp.validate(**record['witness'])
            assert z==F(record['B'])
            sizes=independent(lp,z,record['witness'],raw,err,unit,tr)
            print(name,'date potentials and explicit legal links verified',sizes,z,flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
