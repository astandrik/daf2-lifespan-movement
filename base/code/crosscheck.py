"""Exact consistency checks across independent calculations in the package."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
import csv, json,sys

def main(dir):
    def read(key):
        with (dir/(key+'.csv')).open() as h:return list(csv.DictReader(h))
    def load(key):return json.loads((dir/(key+'.json')).read_text())
    z={(r['study'],r['rule']):F(r['B']) for r in read('optima')}
    axes={(r['study'],r['endpoint']):F(r['B']) for r in read('separate')}
    agg={(r['study'],r['variable'],r['rule']):(F(r['min']),F(r['mean']))for r in read('aggregation')}
    for k in ('O','S','Opos'):
        a,b=axes[k,'T'],axes[k,'V']
        assert z[k,'same']==min(a,b)
        assert z[k,'free']==a+b-1
        assert z[k,'free']<=z[k,'order']<=z[k,'rows']<=z[k,'same']
        assert (z[k,'same']<0 if k=='S' else z[k,'free']>0)
    for tag,k in product(('O','S'),('X','Y')):
        low,mid,high=[agg[tag,k,m] for m in ('order','rows','same')]
        assert low[0]<mid[0]<high[0] and mid[1]<min(low[1],high[1])
        assert mid[0]==z[tag,'rows'] and mid[1]>0
    sw=load('switch')
    assert F(sw['S']['linked']['root'])==F(36942,44183)
    assert F(sw['S']['free_root'])==F(531058,555065)
    for tag in ('O','S'):
        p=[r for r in read('path')if r['study']==tag]
        assert len(p)==(4 if tag=='S' else 2)
        assert F(p[0]['vleft'])==z[tag,'rows']
        assert F(p[-1]['vright'])==agg[tag,'X','rows'][1]
        assert F(sw[tag]['free_low'])==z[tag,'free']
        assert F(sw[tag]['free_mean'])==(axes[tag,'T']+axes[tag,'V'])/2
        if tag=='S':
            assert -F(p[-1]['intercept'])/F(p[-1]['slope'])==F(sw[tag]['linked']['root'])
    for r in read('network'):
        if r['blocks'] in ('rows','order','free'):assert F(r['value'])==z[r['study'],r['blocks']]
    for r in read('limits'):
        s=1 if r['study'].startswith('O')else -1
        assert F(r['left'])*s>0>=F(r['right'])*s
        assert (s*F(r['left'])>=s*F(r['at'])>=s*F(r['right']))
    pr=load('precision')
    assert len(pr['changed_cells'])==1 and pr['tie_order']==[0,0]
    assert F(pr['exact_root'])==F(sw['S']['linked']['root'])
    assert F(pr['exact_mean'])==agg['S','X','rows'][1]
    assert list(map(F,pr['exact_axes']))==[axes['S',k]for k in 'TV']
    for x,y,p,q in pr['exact_aggregate']:
        assert (F(p),F(q))==agg['S','Y' if x=='rows' else 'X',x if y=='rows' else y]
    for test in pr['distinct_comparisons']:
        for name,v in test['modes'].items():
            assert v['exact']==v['rounded'] and v.get('Wexact')==v.get('Wrounded')
    checks=load('validation')
    assert checks['bound']['sharp_equalities']==checks['aligned']['sharp_equalities']==15400
    assert checks['bound']['monotone_rules']==175 and checks['step']==192
    assert checks['explicit_lp']==35 and checks['weighted_rectangles']==200
    assert checks['networks']==dict(chronological=72,unrestricted=160)
    assert load('additional')['joint']==6561
    a,b,c=map(lambda s:load('intervals/'+s),('left','at','right'))
    assert F(b['hours'])==F(21249,1250)
    dh=F(24,84_000_000)
    assert F(b['hours'])-F(a['hours'])==F(c['hours'])-F(b['hours'])==dh
    assert F(a['B'])>0>F(b['B'])==F(c['B'])
    assert F(load('intervals/0')['B'])==z['O','order']
    for hr in [6,12]:
        comp={r['rule']:F(r['B'])for r in read('hours') if r['study']=='O' and int(r['h'])==hr}
        val=F(load('intervals/'+str(hr))['B'])
        assert comp['free']<=val<=comp['order'] and val>0
    assert load('checked-profiles')['programs']==432
    print('Exact comparisons, one-arm order changes, roots, data precision and boundary checks passed.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main(Path(sys.argv[1]))
