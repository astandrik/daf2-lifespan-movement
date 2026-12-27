"""Independent integer verification in the four raw univariate marginals.
No LP model, solver, numerical or spreadsheet libraries are imported."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import Counter
import csv,sys,json

def sign(u,v,unit=1_000_000):
    def win(a,b):
        return a-b>=unit and 10*a>=11*b
    return int(win(u,v))-int(win(v,u))

def check(raw,folder,tag):
    cols=[[int(r[k])for r in raw if r['archive']==tag and r['arm']==a
              and r['flagged']=='0' and int(r['V'])>=0] for a,k in product('XY','TV')]
    levels=[sorted(set(col))for col in cols]
    cert=json.loads((folder/'chronology'/(tag+'.json')).read_text())
    N=cert['total']
    assert N>0 and len(cert['groups'])==9 and all(N%len(col)==0 for col in cols)
    totals=[Counter()for _ in range(4)]
    counts=[]
    rows=0
    seen=set()
    net=mean=0
    sums=[0,0]
    for lab,block in zip(product((-1,0,1),repeat=2),cert['groups']):
        counts.append(0)
        for *idx,w in block:
            assert len(idx)==4 and type(w)==int and w>0
            assert all(type(i)==int and 0<=i<len(g) for i,g in zip(idx,levels))
            assert tuple(idx) not in seen
            seen.add(tuple(idx))
            a,b,c,d=[g[i]for g,i in zip(levels,idx)]
            assert a>=b and c>=d
            pair=(sign(a,c),sign(b,d))
            assert lab==pair
            net+=w*min(pair)
            mean+=w*sum(pair)
            sums[0]+=pair[0]*w
            sums[1]+=pair[1]*w
            for tally,t in zip(totals,(a,b,c,d)):tally[t]+=w
            counts[-1]+=w
            rows+=1
    assert sum(counts)==N
    for col,tally in zip(cols,totals):
        assert tally==Counter({i:s*N//len(col) for i,s in Counter(col).items()})
    def tab(name):
        with (folder/(name+'.csv')).open() as fp:
            return [r for r in csv.DictReader(fp) if r['study']==tag]
    endpoints=tab('separate')
    for k,l in enumerate('TV'):
        target=next(F(r['B'])for r in endpoints if r['endpoint']==l)
        assert F(sums[k],N)==target
    target=next(F(r['B'])for r in tab('optima') if r['rule']=='order')
    assert F(net,N)==target
    info=dict(total=N,cells=rows,counts=counts,net=str(F(net,N)),mean=str(F(mean,2*N)))
    if net<0:
        assert mean>0
        info['zero']=str(F(-2*net,mean-2*net))
    print(tag,info,flush=True)
    return info

def obstruction():
    # T_1 < V_2 in both arms forces both original pairings.
    x=[(2,1),(3,3)]
    y=[(1,1),(4,2)]
    assert all(a[0][0]<a[1][1] for a in (x,y))
    def value(y):
        signs=[(sign(p[0],q[0],1),sign(p[1],q[1],1))for p,q in zip(x,y)]
        return F(sum(map(min,signs)),2),F(sum(map(sum,signs)),4)
    assert value(y)==(F(-1,2),F(1,4)) and value(y[::-1])==(0,0)

def run(table,root):
    with table.open() as fh:
        raw=list(csv.DictReader(fh))
    left,right=[check(raw,root,tag) for tag in ('O','S')]
    assert F(right['zero'])==F(288978,312985)
    obstruction()
    print('Both simultaneous plans meet all three separate lower bounds. Counterexample checked.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
