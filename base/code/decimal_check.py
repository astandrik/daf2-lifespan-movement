"""Verify that the three S roots also work with the literal XML date tokens.

The chronological witness is a feasible point, not a uniquely selected plan.
Repair only the control movement coordinate by legal two-cell swaps.
No row is deleted or reweighted, and no archive date is edited.
"""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json,sys,csv
from check_workbook import read
from verify_profile import sign

def run(raw,table,folder):
    exact=read(raw,table)
    with table.open() as src:rows=list(csv.DictReader(src))
    arms=[[exact[int(r['line'])] for r in rows if r['archive']=='S' and r['arm']==arm
           and not int(r['flagged']) and int(r['V'])>=0]for arm in 'XY']
    axes=[list(k)for group in arms for k in zip(*group)]
    levels=[sorted(set(k))for k in axes]
    for k in levels:
        assert len(k)==len({round(t*10**6)for t in k})
    source=json.loads((folder/'chronology/S.json').read_text())
    N=source['total']
    def acceptable(idx,cell):
        a,b,c,d=[v[z]for v,z in zip(levels,idx)]
        return a>=b and c>=d and (sign(a,c,1),sign(b,d,1))==cell
    good=Counter()
    bad=[]
    for cell,sub in zip(product((-1,0,1),repeat=2),source['groups']):
        for *j,m in sub:
            idx=tuple(j)
            if acceptable(idx,cell):good[cell,idx]+=m
            else:bad.append((cell,idx,m))
    print('Cells of the saved chronological witness that change class',len(bad),
          'mass numerator',sum(m for _,_,m in bad),'of',N)
    changes=[]
    # Valid donor points have strictly larger control movement dates and
    # keep their own sign when given a smaller one. Try the largest mass first.
    donors=sorted(good,key=lambda k:(-good[k],k))
    for cell,idx,amount in bad:
        for partner,other in donors:
            key=(partner,other)
            if not good[key] or other[3]<=idx[3]:continue
            new=idx[:3]+(other[3],)
            changed=other[:3]+(idx[3],)
            if not (acceptable(new,cell) and acceptable(changed,partner)):continue
            move=min(amount,good[key])
            good[key]-=move
            good[cell,new]+=move
            good[partner,changed]+=move
            changes.append((idx,other,move))
            amount-=move
            if not amount:break
        assert not amount,'alternate optimum requires another lift'
    marg=[Counter() for _ in axes]
    sums=[0,0,0]
    for (cell,idx),mass in good.items():
        assert mass>=0 and acceptable(idx,cell)
        for j,t in enumerate(idx):marg[j][levels[j][t]]+=mass
        for j,v in enumerate((min(cell),cell[0],cell[1])):sums[j]+=mass*v
    for col,cnt in zip(axes,marg):
        assert N%len(col)==0 and cnt==Counter({x:n*N//len(col)for x,n in Counter(col).items()})
    assert list(map(lambda x:F(x,N),sums))==[F(-48163,96512),F(21715,144768),F(-19423,289536)]
    info=json.loads((folder/'precision.json').read_text())
    assert info['tie_order']==[0,0]
    ref=info['distinct_comparisons'][0]
    assert (ref['pct'],ref['days'],ref['strict'])==(10,1,False)
    assert ref['modes']['order']['exact']=='-48163/96512'
    assert list(map(F,info['exact_axes']))==[F(z,N)for z in sums[1:]]
    assert F(info['exact_root'])==F(36942,44183)
    assert F(-2*sums[0],sums[1]+sums[2]-2*sums[0])==F(288978,312985)
    losses=sum(F(z) for z in info['exact_max_loss'])
    free=max(-1,-losses,F(sum(sums[1:]),N)-1)
    assert F(-free,F(sum(sums[1:]),2*N)-free)==F(531058,555065)
    print('Swaps (indices of two four-date cells, numerator to exchange)',changes)
    print('Exact XML roots: 36942/44183, 288978/312985, 531058/555065. Timing contacts use the normalized grid.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
