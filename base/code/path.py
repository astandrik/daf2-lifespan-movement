"""Exact lower envelope on the whole min-to-mean interval.

If two feasible lines touch the optimum on the two sides, test their
intersection. A strict improvement gives another line between their slopes.
Both marginal lists are fixed at their original links.
"""
from fractions import Fraction as F
from pathlib import Path
import json,sys
import numpy as np
from compensation import mass
from scalar import included,groups
from transport import Transport,score
from replay import save

def piecewise(tr,x,y,folder,tag):
    a,b=[score(x,y,which=z).astype(np.int64) for z in ('T','V')]
    f=np.minimum(a,b)
    h=np.abs(a-b)
    # The paths are small. Keep lines and sparse plans indexed by their exact prices.
    hits={}
    def at(line,t):return line[0]+t*line[1]
    def evaluate(t):
        if t not in hits:
            p,q=t.numerator,t.denominator
            z,w=tr.solve(2*q*f+p*h,low=-2*q,high=2*q)
            line=mass(w,f),mass(w,h)/2
            assert at(line,t)==z/(2*q)
            hits[t]=line,w
        return hits[t][0]
    def find(left,right):
        if left==right:
            return [left]
        assert left[1]>right[1]
        t=(right[0]-left[0])/(left[1]-right[1])
        assert 0<=t<=1
        best=evaluate(t)
        if at(left,t)==at(best,t):
            return [left,right]
        assert at(best,t)<at(left,t) and right[1]<best[1]<left[1]
        return find(left,best)[:-1]+find(best,right)
    raw=find(evaluate(F(0)),evaluate(F(1)))
    xcuts=sorted(set([F(0),F(1)]+[(r[0]-l[0])/(l[1]-r[1]) for l,r in zip(raw,raw[1:])]))
    parts=[]
    def value(t):return at(evaluate(t),t)
    for t,u in zip(xcuts,xcuts[1:]):
        eq=next(line for line in raw if at(line,t)==value(t) and at(line,u)==value(u))
        if parts and parts[-1][2]==eq:
            parts[-1]=(parts[-1][0],u,eq)
        else:
            parts.append((t,u,eq))
    vertices={t for a,b,_ in parts for t in (a,b)}
    index={}
    for t in sorted(vertices):
        index[str(t)]=len(index)
        (folder/(tag+'_K'+str(index[str(t)])+'.json')).write_text(
            json.dumps(hits[t][1],separators=(',',':'))+'\n')
    tab=[]
    for i,(t,u,eq) in enumerate(parts):
        witness=next(w for line,w in hits.values() if line==eq)
        (folder/(tag+'_L'+str(i)+'.json')).write_text(json.dumps(witness['plan'],separators=(',',':'))+'\n')
        tab.append([tag,i,t,u,value(t),value(u),*eq])
    print(tag,'solver calls',len(hits),'positive-width pieces',len(parts))
    for r in tab:print(*r)
    return tab

def run(src,exe,dest):
    folder=dest/'path'
    folder.mkdir(exist_ok=True)
    table=[]
    with Transport(exe) as tr:
        for tag in ('O','S'):
            x,y=(included(g) for g in groups(src,tag))
            table+=piecewise(tr,x,y,folder,tag)
    save(dest,'path.csv','study part left right vleft vright intercept slope',table)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
