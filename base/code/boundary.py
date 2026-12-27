"""Boundary for free lists under chronology of latent dates only."""
import json,sys
from fractions import Fraction as F
from pathlib import Path
from intervals import build
from scalar import groups,U,included
D=84*U

def run(table,out):
    out.mkdir(exist_ok=True,parents=True)
    x,y=[[(84*t,84*v)for t,v in included(g)]for g in groups(table,'O')]
    at={}
    def solve(e):
        if e not in at:
            p=build(x,y,e,D)
            z,w=p.solve()
            at[e]=(z,w)
            print(e,str(z),w['d'],w['e'],flush=True)
        return at[e][0]
    a,b=12*D//24,24*D//24
    assert solve(a)>0 and solve(b)<=0
    while b>a+1:
        h=(a+b)//2
        if solve(h)>0:a=h
        else:b=h
    t=b-b%2
    for tick,name in [(t-1,'left'),(t,'at'),(t+1,'right')]:
        val=solve(tick)
        cert=dict(hours=str(F(24*tick,D)),B=str(val),witness=at[tick][1])
        (out/(name+'.json')).write_text(json.dumps(cert,separators=(',',':'))+'\n')
    assert solve(t-1)>0 and solve(t+1)<=0
    print('contact',F(t*24,D),float(F(t*24,D)),solve(t-1),solve(t),solve(t+1))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
