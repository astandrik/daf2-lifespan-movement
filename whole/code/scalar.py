"""Scalar margin calculations in integer units, no transport optimizer."""
import csv,sys
from pathlib import Path
from fractions import Fraction
from bisect import bisect_left,bisect_right

U=1_000_000

def groups(path,study):
    with open(path) as src:
        rows=[r for r in csv.DictReader(src) if r['archive']==study]
    return [[{k:int(v) for k,v in r.items() if k not in ('archive','arm')}
        for r in rows if r['arm']==a] for a in ('X','Y')]

def included(group):
    return [(r['T'],r['V']) for r in group if not r['flagged'] and r['V']>=0]

def scalar(x,y,pct=10,t=U):
    # Ordered row thresholds. For fixed upper cut b, search all lower cuts a <= b.
    n,m=len(x),len(y)
    x,y=sorted(x),sorted(y)
    levels=sorted(set(x))
    g=lambda z:max(100*(z+t),(100+pct)*z)
    high=list(map(g,y))
    mass=[(n-bisect_left(x,z))*m for z in levels]
    no_loss=[n*bisect_left(y,(g(z)+99)//100) for z in levels]
    win=[n*bisect_right(high,100*z) for z in levels]
    nr=n*m
    losses=2*nr-max(a+h for a,h in zip(mass,no_loss))
    wins=max(0,max(a+w for a,w in zip(mass,win))-nr)
    def at(b):
        return max(mass[a]+min(no_loss[a],win[b]) for a in range(b+1))+mass[b]+no_loss[b]-3*nr
    net=max(map(at,range(len(levels))))
    return (Fraction(net,nr),Fraction(losses,nr),Fraction(wins,nr))

def collapsed(margins):
    return max(-1,-sum(l for b,l,w in margins),sum(b for b,l,w in margins)+1-len(margins))

if __name__=='__main__':
    for study in ('O','S'):
        X,Y=map(included,groups(Path(sys.argv[1]),study))
        values=[scalar([z[k] for z in X],[z[k] for z in Y]) for k in (0,1)]
        for name,(b,l,w) in zip(('T','V'),values):
            print(study,name, 'net',b,float(b),'max loss',l,float(l),'min win',w,float(w))
        print('free lower',collapsed(values))
