"""Check recorded-link one-round optima directly. Integer arithmetic only."""
from pathlib import Path
from fractions import Fraction as F
from verify import read_data,sgn
import json,sys,csv

def run(d,tab):
    data=read_data(tab)['S']
    X,Y=data['X'],data['Y']
    for label,target in [('min',-371),('mean',-153)]:
        raw=json.loads((d/(label+'.json')).read_text())
        u,v=[{int(i):z for i,z in raw[side].items()}for side in 'XY']
        assert u.keys()==X.keys() and v.keys()==Y.keys()
        assert all(type(z)==int for z in list(u.values())+list(v.values())) and max(v.values())<=0
        def cost(a,b):
            t=sgn(a[0],b[0])
            s=sgn(a[1],b[1])
            return t+s if label=='mean' else min(t,s)
        with (d/(label+'.csv')).open()as fp:
            g=csv.reader(fp)
            assert next(g)==['X_line','Y_line']
            p=[(int(i),int(j))for i,j in g]
        assert sorted(i for i,j in p)==sorted(X)
        assert len({j for i,j in p})==len(X)
        for i,a in X.items():
            for j,b in Y.items():
                assert u[i]+v[j]<=cost(a,b)
        assert sum(cost(X[i],Y[j])for i,j in p)==sum(u.values())+sum(v.values())==target
        print(label,target,'verified by all cell inequalities and an injection. Score',
              F(target,len(X)*(1+(label=='mean'))))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
