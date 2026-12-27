"""Independent replay of the referee's different construction for FULL.
Only positive support of the earlier fractional solutions is an input.
The new links are original-row permutations, without fractional date pairing.
"""
from pathlib import Path
from collections import defaultdict
from math import lcm
import json,sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow
from case import extract,price
from export import write
from verify import verify,read_data

def relink(rows,classes,offset):
    T=sorted(set(r[0] for r in rows))
    V=sorted(set(r[1] for r in rows))
    by_v=defaultdict(list)
    for i in sorted(range(len(rows)),key=lambda k:(rows[k][1],rows[k][2])):
        by_v[rows[i][1]].append(i)
    choices=defaultdict(set)
    for group in classes:
        for atom in group:
            assert atom[4]>0
            choices[T[atom[offset]]].add(V[atom[offset+1]])
    neighbours=[]
    for t,_,_ in rows:
        ids=[k for v in sorted(choices[t]) for k in by_v[v]]
        cut=(12*(1+len(neighbours)))%len(ids)
        neighbours.append(ids[cut:]+ids[:cut])

    # An alternating path, followed without recursion. This is a support
    # search, and does not purport to round an arbitrary fractional optimum.
    owner={}
    for first in range(len(rows)):
        stack=[(first,iter(neighbours[first]))]
        parent={}
        used=set()
        while stack:
            curr,it=stack[-1]
            v=next(it,None)
            if v is None:
                stack.pop()
                continue
            if v in used:continue
            used.add(v)
            if v not in owner:
                while curr!=first:
                    owner[v]=curr
                    curr,v=parent[curr]
                owner[v]=first
                break
            nxt=owner[v]
            parent[nxt]=(curr,v)
            stack.append((nxt,iter(neighbours[nxt])))
        else:
            raise ValueError('No full matching on this support')
    p=[-1]*len(rows)
    for v,i in owner.items():p[i]=v
    assert sorted(p)==list(range(len(rows)))
    return p

def solve(tag,source,out):
    x,y=extract(source/'input.csv',tag)
    classes=json.loads((source/'from-C'/(tag+'.json')).read_text())['groups']
    p,q=relink(x,classes,0),relink(y,classes,2)
    def arm(g,s,xside):
        dates=np.array([(t,g[j][1])for (t,v,i),j in zip(g,s)],dtype=np.int64)
        prices=np.array([price(tuple(map(int,u)),tag,xside)for u in dates])
        return dates,prices
    X,P=arm(x,p,True)
    Y,Q=arm(y,q,False)
    n,m=len(x),len(y)
    D=lcm(n,m)
    tight=np.ones((n,m),dtype=bool)
    scores=[]
    for k in [0,1]:
        a=X[:,k,None];b=Y[None,:,k]
        f=((a-b>=10**6)&(10*a>=11*b)).astype('int8')-((b-a>=10**6)&(10*b>=11*a)).astype('int8')
        scores.append(f)
        if k==1 and tag=='S':
            tight&=~((a==9310475)&(b==10310475))
    scores.append(np.minimum(*scores))
    for k,w in enumerate(scores):
        tight&=(P[:,k,None]+Q[None,:,k]==w)
    i,j=np.nonzero(tight)
    start,end=n+m,n+m+1
    tail=np.concatenate((np.full(n,start),i,np.arange(n,n+m)))
    head=np.concatenate((np.arange(n),j+n,np.full(m,end)))
    capacity=np.concatenate((np.full(n,D//n),np.full(len(j),D),np.full(m,D//m)))
    task=csr_matrix((capacity,(tail,head)),shape=(end+1,end+1))
    solution=maximum_flow(task,start,end)
    assert int(solution.flow_value)==D,solution.flow_value
    matrix=solution.flow[:n,n:n+m].tocoo()
    dest=out/(tag+'_full_support')
    dest.mkdir(exist_ok=True,parents=True)
    write(dest/'links.csv','arm T_line V_line',
       [(side,g[i][2],g[k][2]) for side,g,pp in [('X',x,p),('Y',y,q)]for i,k in enumerate(pp)])
    pairs=[(x[i][2],y[j][2],int(num))for i,j,num in zip(matrix.row,matrix.col,matrix.data)if num>0]
    write(dest/'pairs.csv','X_line Y_line weight',sorted(pairs))
    print(tag,len(pairs),'occupied edges')
    data=read_data(source/'input.csv')[tag]
    info=verify(out,data,tag+'_full_support',False)
    print(tag,info['totals'],'OK')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    for study in 'SO':
        solve(study,Path(sys.argv[1]),Path(sys.argv[2]))
