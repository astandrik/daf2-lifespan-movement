"""Rebuild the 36 hour and 63 rule witnesses. Supply compiled base/code/primal.cpp."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import csv, gzip, sys, json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'base/code'))
from stress import selected, perturb, D
from scalar import U
from transport import Transport, score

def build(binary, dest):
    out = []
    cases = {(a,b):(x,y) for a,b,x,y in selected(ROOT/'base/data/input.csv')}
    with Transport(binary) as tr:
        for table in ['hours','rules']:
            with (ROOT/'base/cert'/(table+'.csv')).open() as f:
                for row in csv.DictReader(f):
                    key = row['study'],row['rule']
                    x,y = cases[key]
                    if table=='hours':
                        sign = -1 if key[0].startswith('O') else 1
                        a,b = perturb(x,y,sign,D*int(row['h'])//24)
                        mat = score(a,b,days=D)
                    else:
                        mat = score(x,y,pct=int(row['pct']),days=U*int(row['days']),
                                    strict=bool(int(row['strict'])))
                    val,plan = tr.solve(mat)
                    assert Fraction(row['B'])==val
                    out.append({'table':table,'row':row,'witness':plan})
    assert Counter(a['table'] for a in out)=={'hours':36,'rules':63}
    source=(json.dumps(out,separators=(',',':'),sort_keys=True)+'\n').encode('ascii')
    with dest.open('xb') as f:
        f.write(gzip.compress(source,compresslevel=9,mtime=0))
    print('PASS',len(out),'primal-dual pairs at the reported values')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    build(*map(Path,sys.argv[1:]))
