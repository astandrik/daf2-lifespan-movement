"""Statzer mean score with recorded internal pairs. Verify with standard Python.
Optional regeneration solves a transportation problem with one slack row.
"""
import argparse, csv, sys
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'cap/code'))
from verify import normalized, gain, table, N, M

TASKS=[('outer',115,88,None),('zero',741,580,None),('q981',327,256,981),('q982',491,384,982)]
EXPECTED=[Q(373,44160),Q(0),Q(-1,13952),Q(59,188544)]

def generate(path,binary):
    sys.path.insert(0,str(ROOT/'whole/code'))
    import numpy as np
    from transport import Transport,score
    x,y=normalized().values()
    X=sorted(x,key=lambda i:(*x[i],i))
    Y=sorted(y,key=lambda j:(*y[j],j))
    c=sum(score([x[i]for i in X],[y[j]for j in Y],which=k)for k in ('T','V'))
    padded=np.vstack([c,np.zeros(M,dtype=np.int64)])
    path.mkdir(parents=True)
    with Transport(binary)as algo:
        for key,r,k,q in TASKS:
            if q:
                val,w=algo.solve(c[:,-q:],low=-2,high=2)
            else:
                val,w=algo.solve(padded,[r]*N+[M*k-N*r],[k]*M,low=-2,high=2)
            if key=='zero':
                # Shift the slack-row potential to zero. Then every control
                # potential is nonpositive by the zero cost on the slack row.
                constant=w['u'][-1]
                u=[t-constant for t in w['u'][:-1]]
                v=[t+constant for t in w['v']]
                assert (sum(u),sum(v),max(v))==(580,-741,0)
                with (path/'prices.csv').open('x',newline='') as f:
                    writer=csv.writer(f,lineterminator='\n')
                    writer.writerow(['arm','line','price'])
                    for label,keys,z in [('X',X,u),('Y',Y,v)]:
                        writer.writerows(sorted((label,i,t)for i,t in zip(keys,z)))
            start=M-q if q else 0
            edges=sorted((X[i],Y[start+j],m)for i,j,m in w['plan']if i<N)
            with (path/(key+'.csv')).open('x',newline='') as f:
                writer=csv.writer(f,lineterminator='\n')
                writer.writerow(['X_line','Y_line','weight'])
                writer.writerows(edges)
            print('generated',key,len(edges))

def check(folder,dat,raw=False):
    x,y=dat.values()
    p={'X':{},'Y':{}}
    for side,idx,value in table(folder/'prices.csv','arm line price'):
        assert int(idx) not in p[side]
        p[side][int(idx)]=int(value)
    a,b=p.values()
    assert a.keys()==x.keys() and b.keys()==y.keys()
    assert sum(a.values())==580 and sum(b.values())==-741 and max(b.values())==0
    def score(i,j):
        return sum(int(gain(t,s))-int(gain(s,t))for t,s in zip(x[i],y[j]))
    # For literal data, check the entire sign matrix, avoiding rounded arithmetic.
    if raw:
        from math import lcm
        den=lcm(*(w.denominator for rows in [x,y]for z in rows.values()for w in z))
        tx,ty=[{i:tuple(int(v*den)for v in z)for i,z in c.items()}for c in (x,y)]
        def sign(t,s):
            return int(t>=max(s+10**6*den,(11*s+9)//10))-int(s>=max(t+10**6*den,(11*t+9)//10))
        def score(i,j):
            return sign(tx[i][0],ty[j][0])+sign(tx[i][1],ty[j][1])
    for i in x:
        assert all(a[i]+b[j]<=score(i,j)for j in y)
    y0=normalized()['Y']
    for (key,r,k,q),value in zip(TASKS,EXPECTED,strict=True):
        left,right=Counter(),Counter()
        z=0
        for row in table(folder/(key+'.csv'),'X_line Y_line weight'):
            i,j,h=map(int,row)
            assert h>0 and i in x and j in y and score(i,j)==a[i]+b[j]
            left[i]+=h
            right[j]+=h
            z+=h*score(i,j)
        assert left==Counter({i:r for i in x})
        assert max(right.values())<=k and all(right[j]==k for j in y if b[j]<0)
        if q:
            remain=sorted(y0,key=lambda j:(*y0[j],j))[-q:]
            assert right==Counter({j:k for j in remain})
        assert z==580*r-741*k and Q(z,2*N*r)==value
        print('literal' if raw else 'microday',key,z,'/ (2 *',N,'*',r,') =',value)
    assert Q(N,982)<Q(580,741)<Q(N,981)
    print('PASS recorded mean. 868608 dual inequalities, 4 match tables')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?',default=ROOT/'cap/observed')
    parser.add_argument('--generate',type=Path)
    parser.add_argument('--raw',type=Path)
    a=parser.parse_args()
    if a.generate:generate(a.folder,a.generate)
    check(a.folder,normalized())
    if a.raw:
        import importlib.util
        sys.path.insert(0,str(ROOT/'whole/code'))
        spec=importlib.util.spec_from_file_location('archive_loader',ROOT/'whole/code/verify.py')
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        data=module.original(a.raw,module.read_data(ROOT/'whole/data/input.csv'))
        check(a.folder,data['S'],True)
