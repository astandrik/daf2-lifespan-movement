"""Direct checks on original spreadsheet decimals. No optimizer or numeric library.
Zero-based positions refer to the two complete S arms in source order.
Keep all saved inputs unmodified. Repair temporary sparse tables only.
"""
from pathlib import Path
from fractions import Fraction as F
from math import lcm
import json, csv, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'base/code'))
from check_workbook import read
base=ROOT/'base/cert'
source=ROOT/'base/data/input.csv'
N=289536
n,m=768,1131

def prepare(raw):
    orig=read(raw,source)
    with source.open() as fp:
        rows=[r for r in csv.DictReader(fp)if r['archive']=='S' and r['flagged']=='0' and int(r['V'])>=0]
    groups=[[r for r in rows if r['arm']==s]for s in 'XY']
    ids=[[int(r['line'])for r in grp]for grp in groups]
    assert [len(t)for t in ids]==[n,m]
    assert [ids[0][188],ids[1][2],ids[0][767],ids[1][1130]]==[5252,4,6342,1771]
    scale=lcm(10**6,*(t.denominator for g in ids for i in g for t in orig[i]))
    exact=[[(int(orig[i][0]*scale),int(orig[i][1]*scale))for i in g]for g in ids]
    rounded=[[(int(r['T'])*(scale//10**6),int(r['V'])*(scale//10**6))for r in grp]for grp in groups]
    assert all((a[0]>=b[1])==(c[0]>=d[1])
               for old,new in zip(rounded,exact)for a,c in zip(old,new)for b,d in zip(old,new))
    return scale,rounded,exact

def evaluate(raw):
    day,(x0,y0),(x,y)=prepare(raw)
    def sign(a,b):
        if a-b>=day and 10*a>=11*b:return 1
        if b-a>=day and 10*b>=11*a:return -1
        return 0
    def pair(u,v):return sign(u[0],v[0]),sign(u[1],v[1])
    def readj(f):return json.loads((base/f).read_text())
    differences=[]
    # Codes in 0..8, grouped by the sign pair. Verify every cost, not just occupied ones.
    labels=[(a,b)for a in (-1,0,1) for b in (-1,0,1)]
    codes=[]
    for i,xi in enumerate(x):
        row=bytearray()
        for j,yj in enumerate(y):
            s=pair(xi,yj)
            if s!=pair(x0[i],y0[j]):differences.append((i,j,s))
            row.append(3*s[0]+s[1]+4)
        codes.append(row)
    assert differences==[(188,2,(-1,0))] and pair(x0[188],y0[2])==(-1,-1)
    assert pair(x0[767],y0[1130])==pair(x[767],y[2])==(1,1)
    assert pair(x[188],y[1130])==(-1,-1)
    def stats(plan,repair=True,left=x,right=y):
        cnt={}
        for i,j,z in plan:
            assert type(i)is type(j)is type(z)is int and z>0 and 0<=i<n and 0<=j<m
            assert (i,j)not in cnt
            cnt[i,j]=z
        if repair:
            for k in [(188,2),(767,1130)]:
                assert cnt[k]>=256
                cnt[k]-=256
            for k in [(188,1130),(767,2)]:cnt[k]=cnt.get(k,0)+256
        a,b=[0]*n,[0]*m
        t=v=c=0
        for (i,j),z in cnt.items():
            a[i]+=z
            b[j]+=z
            s,r=pair(left[i],right[j])
            c+=z*min(s,r)
            t+=z*s
            v+=z*r
        assert a==[377]*n and b==[256]*m
        return t,v,c
    def coeff(plan,repair=True):
        t,v,c=stats(plan,repair)
        return F(c,N),F(t+v-2*c,2*N)
    def price(w,lam,want):
        assert w['total']==N
        u,v=w['u'],w['v']
        assert len(u)==n and len(v)==m and all(type(z)is int for z in u+v)
        p,q=lam.numerator,lam.denominator
        costs=[2*q*min(s,h)+p*abs(s-h)for s,h in labels]
        for a,row in zip(u,codes):
            assert all(a+b<=costs[c] for b,c in zip(v,row))
        assert F(sum(u)*377+sum(v)*256,N*2*q)==want
        low,gap=coeff(w['plan'],bool(lam))
        assert low+gap*lam==want
    with (base/'path.csv').open() as f:pieces=[r for r in csv.DictReader(f)if r['study']=='S']
    assert len(pieces)==4
    knots={}
    for k,r in enumerate(pieces):
        a,b=coeff(readj(f'path/S_L{k}.json'))
        assert a==F(r['intercept']) and b==F(r['slope'])
        for side in ('left','right'):
            lam=F(r[side])
            z=F(r['v'+side])
            assert a+b*lam==z and knots.setdefault(lam,z)==z
    assert len(knots)==5
    for k,lam in enumerate(sorted(knots)):price(readj(f'path/S_K{k}.json'),lam,knots[lam])
    saved=readj('switch.json')['S']['linked']
    root=F(saved['root'])
    assert root==F(36942,44183)
    w=saved['witness']
    a,b=coeff(w['plan'],False)
    assert a+root*b==F(6157,16656991)
    price(w,root,0)
    def opposite(g):return list(zip(sorted(t for t,v in g),sorted((v for t,v in g),reverse=True)))
    t,v,c=stats(readj('witness/S_free.json')['net']['plan'],False,opposite(x),opposite(y))
    assert (t,v,c)==(43430,-19423,-265529)
    print('PASS 868608 literal comparisons, one changed sign. Four recorded lines, five knots, one root.')
    print('Before 6157/16656991. After 0 at',root,'All 6 dual tables valid. Free totals',t,v,c)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    evaluate(Path(sys.argv[1]))
