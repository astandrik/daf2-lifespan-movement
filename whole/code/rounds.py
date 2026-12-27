"""Produce balanced series of one-to-one matchings of intact rows."""
from pathlib import Path
from math import lcm
import csv, gzip, io,sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

def emit(folder):
    with (folder/'pairs.csv').open() as f:
        edges=[[int(t)for t in row]for row in list(csv.reader(f))[1:]]
    xs=sorted(set(i for i,j,w in edges))
    ys=sorted(set(j for i,j,w in edges))
    px={x:i for i,x in enumerate(xs)}
    py={y:i for i,y in enumerate(ys)}
    n,m=len(xs),len(ys)
    denominator=lcm(n,m)
    d,h=denominator//n,denominator//m
    a=np.zeros((m,m),dtype=np.int64)
    for i,j,w in edges:
        a[px[i],py[j]]+=w
    assert (a[:n].sum(axis=1)==d).all() and (a.sum(axis=0)==h).all()
    # Complete to a d-regular bipartite multigraph with dummy mutant vertices.
    spare=[d]*(m-n)
    r=0
    for j in range(m):
        lack=d-h
        while lack:
            v=min(lack,spare[r])
            a[n+r,j]+=v
            spare[r]-=v
            lack-=v
            if not spare[r]:r+=1
    assert r==m-n and (a.sum(axis=0)==d).all() and (a.sum(axis=1)==d).all()
    matchings=[]
    i,j=np.nonzero(a)
    for k in range(d):
        mask=a[i,j]>0
        graph=csr_matrix((np.ones(mask.sum(),np.int8),(i[mask],j[mask])),shape=(m,m))
        p=maximum_bipartite_matching(graph,perm_type='column')
        assert np.array_equal(np.sort(p),np.arange(m)) and np.min(a[np.arange(m),p])>=1
        matchings.append([ys[v]for v in p[:n]])
        a[np.arange(m),p]-=1
    assert not a.any()
    out=io.StringIO()
    writer=csv.writer(out,lineterminator='\n')
    writer.writerow(['round']+xs)
    for k,match in enumerate(matchings,1):writer.writerow([k]+match)
    with (folder/'rounds.csv.gz').open('wb') as f:
        with gzip.GzipFile(filename='',mode='wb',compresslevel=7,fileobj=f,mtime=0) as g:
            g.write(out.getvalue().encode('ascii'))
    print(folder.name,'rounds',d,'controls per round',n,'uses of one control across rounds',h,flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    for tag in ('S_full','O_full'):
        emit(Path(sys.argv[1])/tag)
