"""Conditional sensitivity. No movement interpretation is inferred from equal fields."""
from pathlib import Path
from fractions import Fraction as F
import csv,sys,json
from transport import Transport, score,rectangles

def cases(path):
    with Path(path).open() as f:
        dat=[(r['arm'],int(r['line']),int(r['T']),int(r['V']),int(r['flagged']))
             for r in csv.DictReader(f) if r['archive']=='S']
    assert all(t==v for arm,i,t,v,fl in dat if fl)
    assert max(max(11*t,10*(t+10**6)) for _,_,t,_,_ in dat)<100*10**7
    return dat

def complete(d,cap,free,favour=True):
    top=cap*10**6
    out=[]
    for role in 'XY':
        records=[r for r in d if r[0]==role]
        preferred=(role=='X')==favour
        extra=set(i for _,i,_,_,_ in sorted([z for z in records if z[4]],key=lambda z:(z[2],z[1]))[:free])
        def point(r):
            side,i,t,v,flag=r
            if not flag:
                return (t, v if v>=0 else (t if preferred else 0))
            if not preferred:return (t,t)
            return (top,top if i in extra else v)
        out.append([point(r)for r in records])
    return out

def find(source,exe,dest):
    dest.mkdir(exist_ok=True,parents=True)
    dat=cases(source)
    results={}
    with Transport(exe)as tr:
        def value(k,good=True):
            name=('high-' if good else 'low-')+str(k)
            if name not in results:
                a,b=complete(dat,100,k,good)
                v,w=tr.solve(score(a,b))
                q,z=rectangles(a,b,w)
                assert q==v
                results[name]=(v,z,w)
            return results[name][0]
        assert value(0)<0 and value(677)>0
        lo,hi=0,677
        while hi>lo+1:
            mid=(lo+hi)//2
            if value(mid)>0:hi=mid
            else:lo=mid
        value(0,False);value(643,False)
        keep=[('low-0',0,False),('low-643',643,False),
              ('high-0',0,True),('high-'+str(lo),lo,True),('high-'+str(hi),hi,True),
              ('high-677',677,True)]
        summary=[]
        for name,k,good in keep:
            v,c,w=results[name]
            print(name,v,100*float(v),c,flush=True)
            summary.append([name,k,str(v),*c])
            (dest/(name+'.json')).write_text(json.dumps(w,separators=(',',':'),sort_keys=True)+'\n')
        with (dest/'sensitivity.csv').open('w',newline='') as h:
            wr=csv.writer(h,lineterminator='\n')
            wr.writerow('case k net a_t a_v b_t b_v x1 x2 y1 y2'.split())
            wr.writerows(summary)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    find(*map(Path,sys.argv[1:]))
