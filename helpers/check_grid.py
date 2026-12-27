"""Independent standard-library verification of every score-grid optimum.
No solver, array library, generator functions, or floating-point arithmetic.
"""
from collections import defaultdict
from pathlib import Path
from bisect import bisect_left,bisect_right
from fractions import Fraction as F
from math import lcm
import csv, gzip, json, sys

HERE=Path(__file__).resolve().parents[1]
DATA=HERE/'base/data/input.csv'
DAY=10**6
LISTS={'O':['free','order','rows','plate'],'Opos':['free','order'],
       'S':['same','rows'],'SVhi':['same']}
RULES=[(5,1,0),(10,1,0),(15,1,0),(20,1,0),(10,2,0),(10,3,0),(10,1,1)]

def reconstruct(rows,study,arm,rule):
    pooled=defaultdict(list)
    for r in rows:
        if r['archive']!=study[0] or r['arm']!=arm or int(r['flagged']):
            continue
        t,v=int(r['T']),int(r['V'])
        if v<0:
            if study!='SVhi':continue
            v=t if arm=='X' else 0
        if study=='Opos' and v==0: continue
        assert 0<=v<=t
        pooled[r['plate'] if rule=='plate' else 'all'].append((t,v))
    result=[]
    for group in pooled.values():
        t,v=map(sorted,zip(*group))
        if rule=='rows':result+=group
        elif rule=='plate':
            for z in reversed(v):
                i=bisect_left(t,z)
                result.append((t.pop(i),z))
        elif rule=='order':
            for z in t:
                i=bisect_right(v,z)-1
                assert i>=0
                result.append((z,v.pop(i)))
        else:
            assert rule in ('same','free')
            result+=list(zip(t,v if rule=='same' else reversed(v)))
    return result

def verify(x,y,rec):
    info=rec['row']
    if rec['table']=='hours':
        h=int(info['h'])
        delta=h*DAY//24*(1 if info['study'].startswith('S') else -1)
        assert abs(delta)*24==h*DAY
        x=[(max(0,t+delta),max(0,v+delta)) for t,v in x]
        y=[(max(0,t-delta),max(0,v-delta)) for t,v in y]
        pct,days,strict=10,1,0
    else:
        pct,days,strict=(int(info[k]) for k in ('pct','days','strict'))
    def win(a,b):
        diff=a-b
        return diff>=DAY*days+strict and 100*diff>=pct*b+strict
    def price(a,b):
        if win(b[0],a[0]) or win(b[1],a[1]):return -1
        return int(win(a[0],b[0]) and win(a[1],b[1]))
    n,m=len(x),len(y)
    z=rec['witness']
    u,v=z['u'],z['v']
    den=lcm(n,m)
    assert len(u)==n and len(v)==m and z['total']==den
    assert all(type(p) is int for p in u+v+[z['total']])
    group=defaultdict(list)
    for b,j in zip(y,v):group[j].append(b)
    # For fixed x and column price, the smallest score equals the score
    # at the two column maxima, even if they come from different columns.
    # This holds because the score is a minimum of two decreasing functions.
    for j,items in group.items():
        worst=tuple(map(max,zip(*items)))
        assert all(i+j<=price(a,worst) for a,i in zip(x,u))
    l=[0]*n
    r=[0]*m
    val=0
    for i,j,k in z['plan']:
        assert type(i) is type(j) is type(k) is int and 0<=i<n and 0<=j<m and k>0
        l[i]+=k
        r[j]+=k
        g=price(x[i],y[j])
        assert g==u[i]+v[j]
        val+=g*k
    assert l==[den//n]*n and r==[den//m]*m
    assert F(val,den)==F(sum(u),n)+F(sum(v),m)==F(info['B'])
    return n*m,len(z['plan'])

def main(path):
    with DATA.open() as f: rows=list(csv.DictReader(f))
    with gzip.open(path,'rt',encoding='ascii') as f: items=json.load(f)
    with (HERE/'base/cert/hours.csv').open() as f:hours=list(csv.DictReader(f))
    with (HERE/'base/cert/rules.csv').open() as f:rules=list(csv.DictReader(f))
    assert [(d['table'],d['row']) for d in items]==(
        [('hours',h) for h in hours]+[('rules',r) for r in rules])
    assert len(hours)==36 and len(rules)==63
    expected={(a,b,h) for a,v in LISTS.items() for b in v for h in [0,6,12,24]}
    assert {(r['study'],r['rule'],int(r['h'])) for r in hours}==expected
    expected={(a,b,*s) for a,v in LISTS.items() for b in v for s in RULES}
    assert {(r['study'],r['rule'],int(r['pct']),int(r['days']),int(r['strict'])) for r in rules}==expected
    cells=edges=0
    for item in items:
        r=item['row']
        x,y=(reconstruct(rows,r['study'],arm,r['rule']) for arm in 'XY')
        a,b=verify(x,y,item)
        cells+=a
        edges+=b
    print('PASS 36 shifts, 63 rules,',cells,'dual cells covered,',edges,'positive entries checked')
    # Check that independent failure paths are live.
    import copy
    for failure in ('price','mass','index','value'):
        test=copy.deepcopy(item)
        z=test['witness']
        if failure=='price':z['v'][0]+=100
        if failure=='mass':z['plan'][0][2]+=1
        if failure=='index':z['plan'][0][0]=-1
        if failure=='value':test['row']['B']='2'
        try:verify(x,y,test)
        except AssertionError:continue
        raise RuntimeError('Missed corruption: '+failure)
    print('PASS 4 negative controls')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('enable assertions')
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'grid/grid.json.gz')
