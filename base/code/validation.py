"""Small finite checks. No animal data are read."""
from itertools import product, permutations,combinations_with_replacement
from fractions import Fraction as F
import sys, json
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment,linprog
from network import build
from transport import Transport

def optimum(a):
    i,j=linear_sum_assignment(a)
    return int(a[i,j].sum())

def dates(values):
    return all(0<=v<=t for t,v in values)

def signs(x,y):
    # Micro-units are not needed. Use exact rational days.
    def sign(u,v):
        return int(u-v>=1 and u*10>=v*11)-int(v-u>=1 and v*10>=u*11)
    return tuple(1+sign(a,b) for a,b in zip(x,y))

def parts(n,start=1):
    if not n:yield ()
    for a in range(start,n+1):
        for rest in parts(n-a,a):
            yield (a,)+rest

def ladder(n,category,variable_x,base):
    G=lambda t:max(t+1,11*t/10)
    if category==0:
        d=[base]
        for _ in range(n-1):
            d.append(G(G(d[-1])))
        if variable_x:
            return d,[G(x) for x in d[:-1]]
        d=d[::-1]
        return d,[G(y) for y in d[1:]]
    assert category==1
    s=[base+F(i,2*n) for i in range(n)]
    if variable_x:
        return list(map(G,s)),s[1:]
    return s[::-1],list(map(G,s[::-1][1:]))

def matrices(parts,i,j,left,aligned=False):
    N=max(parts)
    v,b=ladder(N,j,left,F(1))
    t,a=ladder(N,i,left,max(v+b)+1)
    h=max(t+a)
    flat=(max(h+1,11*h/10),)*2
    P,P1,Q=[],[],[]
    for size in parts:
        p=[(t[k],v[N-k-1]) for k in range(size)]
        q=[(t[k],v[N-k-2]) for k in range(size-1)]+[(t[size-1],v[N-1])]
        if aligned:q=[(t[k],v[N-size+k]) for k in range(size)]
        check_order(p,q)
        P+=p
        P1+=q
        count=size//2 if aligned else size-1
        Q.extend((a[k],b[N-k-2]) for k in range(count))
        Q.extend([flat]*(size-count))
    assert dates(P+P1+Q)
    def table(z):
        return np.array([[signs(x,y) if left else signs(y,x) for y in Q] for x in z])
    return table(P),table(P1)

def check_order(p,q):
    x,y=zip(*p)
    assert sorted(x)==sorted(a for a,b in q) and sorted(y)==sorted(b for a,b in q)
    for a,b in product(x,y):
        assert sum(t<=a and v<=b for t,v in p)<=sum(t<=a and v<=b for t,v in q)

def sharp(nmax=7,aligned=False):
    designs,cases=0,0
    A=[]
    for z in product([-1,0,1],repeat=9):
        a=np.array(z).reshape(3,3)
        if min(np.diff(a,axis=0).min(),np.diff(a,axis=1).min())<0:continue
        gap=np.minimum(a[:,2:3],a[2:3,:])-a
        i,j=np.unravel_index(gap[:2,:2].argmax(),(2,2))
        A.append((a,int(gap[i,j]),i,j))
    pos=sum(d>0 for _,d,_,_ in A)
    for n in range(1,nmax+1):
        for p in parts(n):
            for left in (True,False):
                bank={(i,j):matrices(p,i,j,left,aligned) for i,j in product(range(2),repeat=2)}
                designs+=1
                for a,d,i,j in A:
                    M,M1=bank[i,j]
                    b,c=(optimum(a[x[:,:,0],x[:,:,1]]) for x in (M,M1))
                    exp=sum(z//2 for z in p) if aligned else n-len(p)
                    assert b-c==exp*d,(p,a,b,c)
                    cases+=1
    return dict(monotone_rules=len(A),defective=pos,max_n=nmax,designs=designs,sharp_equalities=cases)

def cycle():
    # The 6-cycle restriction. Row positions correspond to T=4,5,5.5.
    A=(1,3,2)
    B=(2,1,3)
    Y=[(5,2),(5,2),(6,3)]
    links=[v for v in permutations((1,2,3)) if all(z in (A[k],B[k]) for k,z in enumerate(v))]
    assert set(links)=={A,B}
    # Keep the high death just half a day above 5. The cell (5.5,3) is
    # neutral against (5,2). Moving it to a full day would create a win.
    def rows(v):return list(zip((4,5,F(11,2)),v))
    def matrix(p,q):return np.array([[min(signs(x,y))-1 for y in q] for x in p])
    for v in links:
        assert optimum(matrix(rows(v),Y))==-2
    assert optimum(matrix(rows(A)+rows(B),Y*2))==-5
    # Fractional upper on number of losses for any real mixing fraction follows
    # from Hall cuts. Check every entry underpinning both cut inequalities.
    c1,c2=matrix(rows(A),Y),matrix(rows(B),Y)
    assert sum((c1[:,0]<0))==1 and sum((c2[:,0]<0))==2
    assert c2[-1,:].min()==0
    # Negative control at the full-day tie.
    old=list(zip((4,5,6),A))+list(zip((4,5,6),B))
    assert optimum(matrix(old,Y*2))==-4
    return dict(linkages=2,integer='-2/3',fractional='-5/6')

def scalar_opt(a):
    # Direct integer assignment after common replication of unequal group sizes.
    n,m=a.shape
    d=int(np.lcm(n,m))
    return F(optimum(np.repeat(np.repeat(a,d//n,axis=0),d//m,axis=1)),d)

def arbitrary(rng):
    free,ordered=0,0
    for d,top in product(range(2,6),[1,2,3,5]):
        for _ in range(10):
            n,m=map(int,rng.integers(2,6,size=2))
            a=[rng.integers(-1,top,size=(n,m)) for k in range(d)]
            X=[tuple([i]*d) for i in range(n)]
            Y=[tuple([j]*d) for j in range(m)]
            net,total=build([X],[Y],False,a)
            flow=F(net.solve()[0],total)
            cap=max(sum(scalar_opt(np.minimum(z,t)) for z in a)-(d-1)*t for t in range(-1,top))
            assert cap==flow
            free+=1
    for n in [2,3,4]:
        for t in range(24):
            def sample():
                v=list(map(int,rng.integers(0,5,size=n)))
                u=[j+int(rng.integers(0,5)) for j in v]
                return list(zip(u,v))
            def feasible(x):
                a,b=zip(*x)
                return [list(zip(a,p)) for p in set(permutations(b)) if all(i>=j for i,j in zip(a,p))]
            def val(p,q):
                return optimum(np.array([[min(A[k][x[k],y[k]] for k in (0,1))
                                       for y in q] for x in p]))
            X,Y=sample(),sample()
            A=[rng.integers(-4,5,size=(9,9)) for k in (0,1)]
            net,total=build([X],[Y],True,A)
            assert total==n
            z=net.solve()[0]
            ans=min(val(p,q) for p,q in product(feasible(X),feasible(Y)))
            assert z==ans
            ordered+=1
    return dict(unrestricted=free,chronological=ordered)

def oracle_unequal(rng):
    # Generic four-marginal LP with all legal tuples, no endpoint selection.
    # Float comparison is supplemental to integer network certificates.
    for _ in range(35):
        n,m=map(int,rng.integers(2,6,size=2))
        def sample(k):
            u=rng.integers(0,4,size=k)
            return list(zip((u+rng.integers(0,4,size=k)).tolist(),u.tolist()))
        x,y=sample(n),sample(m)
        c=[rng.integers(-5,7,size=(8,8)) for k in (0,1)]
        net,total=build([x],[y],True,c)
        z=net.solve()[0]
        obj,cols=[],[]
        for i,j,r,s in product(range(n),range(n),range(m),range(m)):
            t,v,w,b=x[i][0],x[j][1],y[r][0],y[s][1]
            if v>t or b>w:continue
            col=np.zeros(2*(n+m))
            col[[i,n+j,2*n+r,2*n+m+s]]=1
            cols.append(col)
            obj.append(min(c[0][t,w],c[1][v,b]))
        sol=linprog(obj,A_eq=np.stack(cols,axis=1),b_eq=[total//n]*(2*n)+[total//m]*(2*m),method='highs-ds')
        assert sol.success and abs(sol.fun-z)<1e-7
    return 35

def rectangle_search(rng,tr):
    count=0
    for n,m in product(range(1,6),repeat=2):
        for trial in range(8):
            X,Y=(rng.integers(0,6,size=(k,2)) for k in (n,m))
            def G(v):
                return np.where(v%2==0,v+2,v+1)
            x=X[:,None,:]
            y=Y[None,:,:]
            good=np.all(x>=G(y),axis=2)
            bad=np.any(y>=G(x),axis=2)
            c=good.astype(int)-bad.astype(int)
            def weights(k):
                return np.diff(np.array([0,*sorted(rng.choice(range(1,9),k-1,replace=False)),9],dtype=np.int64))
            p,q=weights(n),weights(m)
            answer,_=tr.solve(c,p,q)
            exact=optimum(np.repeat(np.repeat(c,p,axis=0),q,axis=1))
            assert answer==F(exact,9)
            grid=list(product(*map(set,X.T)))
            best=-9
            for a,b in product(grid,repeat=2):
                if a[0]>b[0] or a[1]>b[1]:continue
                P=sum(p[np.all(X>=z,axis=1)].sum() for z in (a,b))
                H=np.all(Y<G(np.array(b)),axis=1)
                J=np.all((Y<G(np.array(a)))&(G(Y)<=b),axis=1)
                best=max(best,P+q[H].sum()+q[J].sum()-27)
            assert best==exact
            count+=1
    return count

def step_examples():
    cases=0
    for n in range(1,10):
        for p in parts(n):
            for left in (True,False):
                y=(3,1) if left else (4,2)
                spare=(4,2) if left else (3,1)
                def val(z):
                    u,v=(z,y) if left else (y,z)
                    return int(u[0]>=v[0] and u[1]>=v[1] and u!=v)
                gap=0
                for m in p:
                    before=[(3,2),(4,1)]*(m//2)+[spare]*(m%2)
                    after=[(3,1),(4,2)]*(m//2)+[spare]*(m%2)
                    check_order(before,after)
                    gap+=sum(map(val,before))-sum(map(val,after))
                assert gap==sum(z//2 for z in p)
                cases+=1
    return cases

def run(exe,out):
    rng=np.random.default_rng(361009)
    data=dict(bound=sharp(),aligned=sharp(aligned=True),step=step_examples(),nonprefix=cycle())
    with Transport(exe) as tr:
        data['weighted_rectangles']=rectangle_search(rng,tr)
    data['networks']=arbitrary(rng)
    try:
        build([[(0,0)]],[[(0,0)]],True,[np.array([[0.25]])]*2)
    except ValueError as e:
        assert 'integer cost' in str(e)
    else:
        raise AssertionError('fractional data must not be silently truncated')
    data['explicit_lp']=oracle_unequal(rng)
    print(json.dumps(data,sort_keys=True))
    out.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]),Path(sys.argv[2]))
