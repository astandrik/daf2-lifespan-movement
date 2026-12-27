"""Extra boundary checks of the reader's conditional examples.
Input dates remain normalized microdays. The calculation uses tenths of a microday.
"""
from pathlib import Path
from fractions import Fraction as F
import sys,json
from transport import score,Transport
from censor import cases
UNIT=10_000_000

def fill(data,cap,n,high=True,late=False,interior=False):
    result=[]
    eps=10 if interior else 0
    for j in 'XY':
        higher=high==(j=='X')
        grp=[row for row in data if row[0]==j]
        flags=[(f,i)for _,i,f,v,blocked in grp if blocked]
        eligible={i for f,i in sorted(flags,reverse=late)[:n]}
        points=[]
        for _,i,t,v,flag in grp:
            f=t*10
            if flag:
                z=cap-eps if higher else f+3*eps
                if i in eligible:w=(z-eps if higher else f+eps)
                else:w=f
            else:
                z=f
                w=v*10 if v>=0 else (z-eps if higher else eps)
            assert z>=w>=0
            points.append((z,w))
        result.append(points)
    return result

def run(src,bin,folder):
    rows=cases(src)
    f=sorted(t for h,i,t,v,k in rows if h=='X' and k)
    assert len(f)==677 and f[350]==24719954 and max(f)==54595012
    assert sum(t<32636620 for t in f)==563
    def solve(*args,**kw):
        x,y=fill(rows,*args,**kw)
        return opt.solve(score(x,y,days=UNIT))[0]
    with Transport(bin) as opt:
        late=solve(100*UNIT,284,late=True)
        assert late==F(-393751,1314808)
        print('Latest 284',late,'vs earliest',F(3,164351))
        end=F(307361,1314808)
        for n,ans in [(0,F(-63329,164351)),(283,F(-20,14941)),(284,F(3,164351)),
                      (350,F(223*350-63329,164351)),(351,F(29665,328702)),
                      (562,F(306469,1314808)),(563,end),(677,end)]:
            value=solve(100*UNIT,n)
            assert value==ans
            if n in (0,283,284,350,563,677):assert solve(545950120,n)==ans
            if n in (0,283,284,677):assert solve(100*UNIT,n,interior=True)==ans
            print('Budget',n,value,flush=True)
        for n,cap in [(0,761956888),(643,629878458)]:
            z=[solve(cap+d,n,False) for d in (-1,0,1)]
            assert z==[F(-1473,1474),F(-1),F(-1)]
            q=json.loads((folder/f'low-{n}.json').read_text())
            x,y=fill(rows,cap,n,False)
            c=score(x,y,days=UNIT)
            assert all(int(c[i,j])==-1 for i,j,w in q['plan'])
            assert solve(100*UNIT,n,False,interior=True)==-1
            print('Lower contact',n,F(cap,UNIT),'below, at, above',*z,flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
