"""Translate a search trace to certificates indexed by the original source rows."""
from pathlib import Path
from case import extract
import csv,sys

def write(path,head,rows):
    with path.open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)

def materialize(inputfile,trace,folder,key):
    src=Path(trace).read_text().splitlines()
    assert src[0]=='0'
    group=key[0]
    X,Y=extract(inputfile,group)
    n,m=len(X),len(Y)
    pairs=[]
    for p,g in zip(src[1:3],[X,Y]):
        order=list(map(int,p.split()))
        if len(order)==len(g)+1 and order[-1]==-1:order.pop()
        assert sorted(order)==list(range(len(g)))
        assert all(g[i][0]>=g[j][1]for i,j in enumerate(order))
        pairs.append([(g[i][2],g[j][2])for i,j in enumerate(order)])
    edges=[]
    for row in src[3:]:
        i,j,w=map(int,row.split())
        assert w>0 and 0<=j<m
        if i==n:
            assert 'inject' in key
            continue
        assert 0<=i<n
        edges.append([X[i][2],Y[j][2],w])
    dest=Path(folder)/key
    dest.mkdir(parents=True,exist_ok=True)
    write(dest/'links.csv','arm T_line V_line',[(side,t,v) for side,lst in zip('XY',pairs) for t,v in sorted(lst)])
    write(dest/'pairs.csv','X_line Y_line weight',sorted(edges))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    materialize(*sys.argv[1:])
