"""Regenerate exact witnesses. Run only inside a fresh output directory."""
import csv,json,sys
from pathlib import Path
from fractions import Fraction as F
from scalar import groups,included,scalar,collapsed,U
from transport import Transport,linked,score,rectangles
import numpy as np

def save(dest,file,header,rows):
    with (dest/file).open('w',newline='') as fh:
        w=csv.writer(fh,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def populations(src):
    for study in ('O','S'):
        arms=groups(src,study)
        X,Y=map(included,arms)
        yield study,X,Y
        if study=='O':
            yield 'Opos',[x for x in X if x[1]>0],[y for y in Y if y[1]>0]
            def valid(g):
                return [(r['movement'],r['V']) for r in g if r['V']<=r['movement']<=r['T']]
            yield 'Ostill',*map(valid,arms)
        if study=='S':
            # Explicit adverse and favorable completions. No event information
            # is asserted for flagged rows. For missing V retain observed T.
            small,big=(0,0),(1000*U,1000*U)
            def fill(g,fav,all_rows):
                return [(big if fav else small) if r['flagged'] else
                   (r['T'],r['V'] if r['V']>=0 else r['T'] if fav else 0)
                   for r in g if all_rows or not r['flagged']]
            for all_rows in (False,True):
                for fav in (False,True):
                    tag=('Sall' if all_rows else 'SV')+('hi' if fav else 'lo')
                    yield tag,fill(arms[0],fav,all_rows),fill(arms[1],not fav,all_rows)

def analyze(src,exe,dest):
    dest.mkdir(exist_ok=True,parents=True)
    cert=dest/'witness'
    cert.mkdir(exist_ok=True)
    lines,axis,other=[],[],[]
    def record(name,obj):
        with (cert/(name+'.json')).open('w') as fh:
            json.dump(obj,fh,sort_keys=True,separators=(',',':'))
            fh.write('\n')
    with Transport(exe) as tr:
        for key,X,Y in populations(src):
            n,m=len(X),len(Y)
            base=key in ('O','S','Opos')
            if base:
                stats=[]
                for k,name in enumerate('TV'):
                    s=scalar([r[k] for r in X],[r[k] for r in Y])
                    c=score(X,Y,which=name)
                    wts={}
                    for metric,ar,expect in zip(('net','negLoss','win'),(c,np.minimum(c,0),np.maximum(c,0)),(s[0],-s[1],s[2])):
                        val,wts[metric]=tr.solve(ar)
                        assert val==expect
                    record(f'{key}_{name}',wts)
                    stats.append(s)
                    axis.append([key,name,n,m,*s])
                free=collapsed(stats)
            actual=score(X,Y)
            paired=F(int(actual.sum()),n*m)
            w=F(int((actual==1).sum()),n*m)
            diff=[F(sum(x[k] for x in X),n*U)-F(sum(y[k] for y in Y),m*U) for k in (0,1)]
            other.append([key,n,m,paired,w,*diff])
            subset=('rows','same','order','free') if base else ('rows',)
            for rule in subset:
                x,y=linked(X,rule),linked(Y,rule)
                c=score(x,y)
                b,t=tr.solve(c)
                h,wh=tr.solve(np.maximum(c,0))
                r,cuts=rectangles(x,y,t)
                assert b==r
                if rule=='free':
                    assert b==free and h==max(0,sum(row[2] for row in stats)-1)
                if rule=='rows':
                    assert b<=paired and h<=w
                if base:
                    assert b<=min(row[0] for row in stats)
                record(f'{key}_{rule}',dict(net=t,win=wh))
                lines.append([key,rule,n,m,b,h,*cuts])
                print(key,rule,n,m,b,round(float(b)*100,5),h,flush=True)
    save(dest,'optima.csv','study rule n m B W a_t a_v b_t b_v A Bcount J H',lines)
    save(dest,'separate.csv','study endpoint n m B maxLoss minWin',axis)
    save(dest,'summary.csv','study n m independent independentWin meanTdiff meanVdiff',other)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    analyze(*map(Path,sys.argv[1:]))
