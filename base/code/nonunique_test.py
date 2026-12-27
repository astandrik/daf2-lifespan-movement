"""A different optimal chronology can change a displayed class count.
This regression checks that objective verification and illustration stay distinct.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter
from itertools import product
import json,csv,sys,subprocess,shutil
from verify_profile import check,sign

def run(root):
    src=root/'cert'
    with (root/'data/input.csv').open() as f:r=list(csv.DictReader(f))
    grids=[sorted(set(int(x[k])for x in r if x['archive']=='S' and x['arm']==g
        and x['flagged']=='0' and int(x['V'])>=0)) for g,k in product('XY','TV')]
    old=json.loads((src/'chronology/S.json').read_text())
    sums=Counter()
    for cells in old['groups']:
        for *indexes,n in cells:
            sums[tuple(t[j]for t,j in zip(grids,indexes))]+=n
    p=(27219954,27157454,30016123,25036956)
    q=(33574178,32844954,30599456,29886620)
    assert min(sums[p],sums[q])>=1
    sums[p]-=1;sums[q]-=1
    sums[p[:3]+q[3:]]+=1
    sums[q[:3]+p[3:]]+=1
    new=[[]for _ in range(9)]
    for pos,n in sorted(sums.items()):
        if n:
            a,b,c,d=pos
            k=(sign(a,c)+1)*3+(sign(b,d)+1)
            new[k].append([t.index(z)for t,z in zip(grids,pos)]+[n])
    with TemporaryDirectory() as tmp:
        alt=Path(tmp)/'results'
        alt.mkdir()
        for f in src.glob('*.csv'):shutil.copyfile(f,alt/f.name)
        shutil.copytree(src/'chronology',alt/'chronology')
        (alt/'chronology/S.json').write_text(json.dumps(dict(total=old['total'],groups=new)))
        left=check(r,src,'S')
        right=check(r,alt,'S')
        assert all(left[k]==right[k]for k in ['net','mean','zero','total'])
        assert left['counts']!=right['counts']
        for i,extra in enumerate([[],[src]]):
            out=Path(tmp)/str(i)
            subprocess.run([sys.executable,'-B',root/'code/tables.py',alt,out,*extra],check=True)
            same=(out/'classes.tex').read_bytes()==(root/'paper/tables/classes.tex').read_bytes()
            assert same==bool(i)
        print('Alternate witness accepted. Display differs unless explicitly tied to the given example.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
