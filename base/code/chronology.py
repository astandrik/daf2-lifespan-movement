"""Produce a compact simultaneous feasible-plan certificate."""
from pathlib import Path
from fractions import Fraction as F
import json,sys
from scalar import groups,included
from profiles import Problem

def expand(block):
    # One common quantile coupling per sign pair. No replicated arrays.
    slots=[[[i,m]for i,m in enumerate(axis)if m>0] for axis in block]
    pos=[0]*4
    while all(i<len(a) for a,i in zip(slots,pos)):
        cells=[a[i] for a,i in zip(slots,pos)]
        take=min(c[1] for c in cells)
        yield [c[0] for c in cells]+[take]
        for h,c in enumerate(cells):
            c[1]-=take
            if c[1]==0:pos[h]+=1
    assert all(j==len(a) for a,j in zip(slots,pos))

def run(src,folder):
    folder.mkdir(exist_ok=True,parents=True)
    for tag in ['S','O']:
        x,y=map(included,groups(src,tag))
        prob=Problem(x,y)
        r,c=prob.solve(F(9,10))
        line,block,d=prob.decode(r,c)
        print('line',tag,line,'denominator',d,'endpoint',sum(line),flush=True)
        items=[list(expand(q)) for q in block]
        data=dict(total=prob.N*d,groups=items)
        (folder/(tag+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
