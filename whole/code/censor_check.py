"""Independent finite checks for the conditional censoring scenarios."""
import csv,json,sys
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from math import lcm
from verify import sgn,gains,U

def recover(rows,k,upper):
    def apply(arm):
        all_rows=[r for r in rows if r['arm']==arm]
        favour=(arm=='X')==upper
        values=[(int(r['T']),int(r['V']),int(r['flagged']),int(r['line']))for r in all_rows]
        order=sorted((f,i) for f,v,c,i in values if c)
        allow={i for f,i in order[:k]}
        out=[]
        for t,v,c,i in values:
            assert not c or t==v
            if not c:
                out.append((t,v if v>=0 else (t if favour else 0)))
            elif favour:
                out.append((100*U,100*U if i in allow else t))
            else:
                out.append((t,t))
        return out
    return apply('X'),apply('Y')

def validate(w,x,y):
    n,m=len(x),len(y)
    den=w['total']
    assert den==lcm(n,m)
    u,v=w['u'],w['v']
    assert len(u)==n and len(v)==m and all(type(a)is int for a in u+v)
    # The cell inequality u_i + v_j <= min(sT,sV) can be checked
    # separately on each coordinate against the maximal Y at each v_j.
    for label in set(v):
        opponents=[z for z,h in zip(y,v) if h==label]
        T=max(b[0]for b in opponents)
        V=max(b[1]for b in opponents)
        for (a,b),p in zip(x,u):
            assert p+label<=min(sgn(a,T),sgn(b,V))
    rs=Counter();cs=Counter();total=0
    for i,j,numer in w['plan']:
        assert type(numer)is int and numer>0 and 0<=i<n and 0<=j<m
        rs[i]+=numer;cs[j]+=numer
        t,vx=x[i];r,vy=y[j]
        score=min(sgn(t,r),sgn(vx,vy))
        assert score==u[i]+v[j]
        total+=score*numer
    assert rs==Counter({i:den//n for i in range(n)})
    assert cs==Counter({j:den//m for j in range(m)})
    assert total==sum(u)*(den//n)+sum(v)*(den//m)
    return F(total,den)

def run(d,source):
    with source.open()as handle:rows=[r for r in csv.DictReader(handle) if r['archive']=='S']
    assert len(rows)==3258
    assert max(gains(int(r['T'])) for r in rows)<100*U
    with (d/'sensitivity.csv').open() as fp:tab=list(csv.DictReader(fp))
    assert len(tab)==6
    result={}
    for row in tab:
        name=row['case']
        x,y=recover(rows,int(row['k']),name.startswith('high'))
        ans=validate(json.loads((d/(name+'.json')).read_text()),x,y)
        assert ans==F(row['net'])
        result[name]=ans
    assert result=={'high-0':F(-63329,164351),'high-677':F(307361,1314808),
                    'high-283':F(-20,14941),'high-284':F(3,164351),
                    'low-0':F(-1),'low-643':F(-1)}
    # A single active dual witness with two unit coefficients.
    a=(32914641,24719954)
    b=(39664641,29865787)
    x,y=recover(rows,0,True)
    xx=[sum(t>=r and v>=s for t,v in x) for r,s in (a,b)]
    yy=[sum(all(gains(z)<=l and z<gains(k) for z,k,l in zip(row,a,b)) for row in y),
        sum(all(z<gains(l)for z,l in zip(row,b))for row in y)]
    assert xx==[887,604] and yy==[1264,1596]
    movers=sum(int(r['flagged'])==1 and r['arm']=='X' and int(r['V'])<a[1] for r in rows)
    assert movers==350
    line=lambda k:F(sum(xx)+2*k,len(x))+F(sum(yy),len(y))-3
    assert line(0)==result['high-0']
    for k in range(movers+1):
        assert line(k)==F(223*k-63329,164351) and (line(k)>0)==(k>=284)
    print('6 optimality certificates. Identical active dual and Lipschitz upper bound through k=350.')
    print('k=283',line(283),'k=284',line(284),'first strictly positive = 284 of 677')
    print('These calculations rely on explicitly different observation models.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
