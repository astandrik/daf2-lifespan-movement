"""Short checks for the extra claims accompanying the paired-date analysis."""
from pathlib import Path
from fractions import Fraction as F
from itertools import permutations
from collections import Counter
import csv, json, gzip, sys

ROOT=Path(__file__).resolve().parents[1]
D=10**6

def signs(x,y,unit=1):
    def scalar(t,s):return int(t-s>=unit and 10*t>=11*s)-int(s-t>=unit and 10*s>=11*t)
    return tuple(scalar(t,s)for t,s in zip(x,y))

def three():
    controls=[(7,4),(9,2),(20,20)]
    for v,want in zip([(5,3,1),(3,1,5),(1,3,5)],[-2,-6,-4]):
        x=list(zip([6,8,10],v))
        z=min(sum(sum(signs(i,j))for i,j in zip(x,y))for y in permutations(controls))
        assert z==want
    print('PASS three rows, six assignments for each of three links')

def gap():
    # A mixed difference that depends on the linked control.
    # Endpoint calculations suffice because the displayed cell is affine.
    for lam in (F(0),F(1)):
        def g(t,v,y):
            a,b=signs((t,v),y,2)
            return (1-lam)*min(a,b)+lam*F(a+b,2)
        def contrast(y):return g(10,7,y)+g(14,9,y)-g(10,9,y)-g(14,7,y)
        assert contrast((3,3))==0 and contrast((11,6))==1-lam
    z=F(288978,312985)
    assert (-14+15*z)/24==F(-1178,187791)
    assert min(-14+16*z,-10+11*z)/24==F(12227,1877910)
    assert (F(4,5)/24)==(1-F(4,5))/6==F(1,30)
    print('PASS mixed differences, exact gap and both signs')

def data():
    src=ROOT/'whole/data/input.csv'
    assert src.read_bytes()==(ROOT/'base/data/input.csv').read_bytes()
    with src.open()as f:rows=list(csv.DictReader(f))
    assert len(rows)==5083
    for tag,arm,violations,equal in [('O','X',248,None),('O','Y',231,None),
                                      ('S','X',231,2),('S','Y',435,35)]:
        g=[(int(r['T']),int(r['V'])) for r in rows if r['archive']==tag and r['arm']==arm
           and r['flagged']=='0' and int(r['V'])>=0]
        assert all(t>=v for t,v in g)
        if equal is not None:assert sum(t==v for t,v in g)==equal
        t,v=map(sorted,zip(*g))
        assert sum(ti<vi for ti,vi in zip(t,reversed(v)))==violations
    with gzip.open(ROOT/'grid/grid.json.gz','rt')as f:plans=json.load(f)
    inputs=set()
    for a in plans:
        b=a['row']
        inputs.add((b['study'],b['rule'],b.get('h','0'),b.get('days','1'),b.get('pct','10'),b.get('strict','0')))
    assert len(inputs)==90
    print('PASS complete records, infeasible opposite ranks, 99 rows in 90 settings')

def frontier():
    # Check every knot of the two rational branches after clearing denominators.
    left=F(256,377)
    switches=[F(288978,312985),F(25825,26242),F(1)]
    for w,cap in zip(switches,(left,F(47,63),F(88,115))):
        a,b=(801*w-226)/(796-43*w),(754*w-226)/(796-106*w)
        assert max(a,b)==cap and (a==b)==(cap==F(47,63))
        assert (1-w)*(-113-398*cap)+w*(342-334*cap+max(233-419*cap,186-356*cap))/2==0
    with (ROOT/'base/cert/limits.csv').open()as f:
        cases=list(csv.DictReader(f))
    for r in cases:
        inc=(r['study'],r['rule'])==('O','plate')
        k=int(r['direction'])
        assert F(r['left'])*k<0 and F(r['right'])*k>0 and (F(r['at'])*k>0)==inc
        if r['study']=='Opos':
            assert f"{float(F(r['hours'])):.6f}"=={'free':'11.880629','order':'18.927451'}[r['rule']]
    print('PASS selection frontier knots and contact inclusions')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    three()
    gap()
    data()
    frontier()
