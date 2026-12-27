"""Second calculation of the prefix networks, via reverse feasible ranks."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from scalar import groups, included
from transport import Transport, score
import csv,sys,json

def down(rows):
    t=sorted(v[0] for v in rows)
    out=[]
    for v in sorted((r[1] for r in rows),reverse=True):
        idx=next(i for i,t0 in enumerate(t) if t0>=v)
        out.append((t.pop(idx),v))
    return out

def blocks(group,key):
    b=defaultdict(list)
    for r in group:
        if not r['flagged'] and r['V']>=0:
            b[r.get(key,0)].append((r['T'],r['V']))
    return list(b.values())

def join(group,key):
    if key=='free':
        a,c=zip(*included(group))
        return list(zip(sorted(a),sorted(c,reverse=True)))
    bucket=blocks(group,'line' if key=='rows' else key)
    return [pair for h in bucket for pair in down(h)]

def audit(src,exe,folder):
    with (folder/'network.csv').open() as f:
        entries=list(csv.DictReader(f))
    assert len(entries)==8
    target=folder/'rank'
    target.mkdir(exist_ok=True)
    with Transport(exe) as tr:
        for r in entries:
            tag,key=r['study'],r['blocks']
            sides=groups(src,tag)
            X,Y=(join(g,key) for g in sides)
            value,witness=tr.solve(score(X,Y))
            assert value==Fraction(r['value'])
            if key in ('device','plate'):
                (target/(key+'.json')).write_text(json.dumps(witness,separators=(',',':'))+'\n')
            print(tag,key,value,'exact')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
