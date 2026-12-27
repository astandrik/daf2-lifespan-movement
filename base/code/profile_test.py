"""Compare the nine sign groups to an exhaustive list of legal quadruples.
These are floating LP checks. The archive certificates use exact arithmetic.
"""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
from math import lcm
from profiles import Problem,categories
from verify_profile import sign
from chronology import expand
from scipy.optimize import linprog
import numpy as np
import sys,json

def full(x,y,values,day):
    n,m=len(x),len(y)
    cols=[];prices=[]
    for i,j,k,l in product(range(n),range(n),range(m),range(m)):
        t,v,u,z=x[i][0],x[j][1],y[k][0],y[l][1]
        if t<v or u<z:continue
        c=np.zeros(2*(n+m))
        c[[i,n+j,2*n+k,2*n+m+l]]=1
        cols.append(c)
        prices.append(values[sign(t,u,day),sign(v,z,day)])
    tot=lcm(n,m)
    r=linprog(prices,A_eq=np.stack(cols,axis=1),b_eq=[tot//n]*(2*n)+[tot//m]*(2*m),
              method='highs-ds')
    assert r.success
    return r.fun,len(cols)
def compressed(p,prices):
    obj=np.zeros(len(p.bounds))
    for pair,ids in zip(categories,p.inds):
        obj[ids[0][-1]]=prices[pair]
    sol=linprog(obj,A_eq=p.A,b_eq=p.b,A_ub=p.U,b_ub=np.zeros(len(p.edges)),
                  bounds=p.bounds,method='highs-ds')
    assert sol.success
    _,block,d=p.decode(sol,obj)
    value=0
    for cell,amounts in zip(categories,block):
        for i,j,k,l,mass in expand(amounts):
            t,v,u,z=[arr[ind] for arr,ind in zip(p.values,[i,j,k,l])]
            assert t>=v and u>=z and (sign(t,u,2),sign(v,z,2))==cell
            value+=prices[cell]*mass
    assert abs(sol.fun-value/d)<1e-7
    return sol.fun

def run(path):
    rng=np.random.default_rng(2612102)
    count=0
    choices=0
    for trial in range(144):
        def draw(n):
            return [tuple(sorted(map(int,a),reverse=True)) for a in rng.integers(0,30,size=(n,2))]
        n,m=map(int,rng.integers(2,6,size=2))
        X,Y=draw(n),draw(m)
        if trial==0:X,Y=[(4,2),(6,6)],[(2,2),(8,4)]
        p=Problem(X,Y,days=2)
        for row in (list(map(int,rng.integers(-7,8,size=9))),[min(t) for t in categories],
                    [sum(t) for t in categories]):
            price=dict(zip(categories,row))
            a,e=full(X,Y,price,2)
            b=compressed(p,price)
            assert abs(a-b)<1e-7
            count+=1
            choices+=e
    data=dict(data_sets=144,programs=count,candidate_columns=choices,absolute_tolerance=1e-7)
    print(data)
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]))
