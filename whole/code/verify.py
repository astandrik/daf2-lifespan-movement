"""Independent, solver-free checks. Only the Python standard library is required.

All lower bounds below use counts on four unsorted raw lists. No optimality
or convergence assertion about a numerical routine is an input.
"""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from math import gcd,lcm
from zipfile import ZipFile
from xml.etree import ElementTree as XML
import csv,gzip,json,sys,argparse
from fetch import check

U=10**6
# (T,V) lower and upper corner for the two scalar comparisons,
# then lower and upper corner for the joint comparison, then
# two within-Y cutoffs used in the chronology lower bound.
CUT={
 'S_full':((32824120,25407454),(39664641,30682789),
           (31331308,30682789),(39664641,38331308),(34464439,43631106)),
 'S_inject':((32824120,26974456),(39664641,32636620),
             (31365845,30682789),(39664641,38331308),(34490786,43631106)),
 'O_full':((8812500,6187520),(10812510,8187490),
           (8812500,6437480),(10812510,8395880),(9812500,11893761)),
 'O_inject':((8812500,6270810),(10812510,8229210),
             (8812500,6437480),(10812510,8437470),(9812500,11893761))}
# Separate total scores T, V, joint, then the matched denominator.
EXPECTED={'S_full':(43430,-19423,-144489,289536),'O_full':(546562,462998,285102,832614),
          'S_inject':(8,-168,-511,768),'O_inject':(594,503,309,906)}
ROOT=Q(288978,312985)
ORDERS=('S_full','S_full_alt','S_full_support','O_full','O_full_support',
        'S_inject','S_inject_alt','O_inject')
def read_data(path):
    dat={k:{s:{} for s in 'XY'}for k in 'SO'}
    with path.open() as fp:
        for r in csv.DictReader(fp):
            if r['flagged']!='0' or int(r['V'])<0:continue
            g=dat[r['archive']][r['arm']]
            i=int(r['line'])
            assert i not in g
            g[i]=(int(r['T']),int(r['V']))
    for k,n,m in [('S',768,1131),('O',906,919)]:
        assert [len(dat[k][s]) for s in 'XY']==[n,m]
    return dat

def original(folder,normalized):
    def scale(t):return Q(t)*U
    def exact(path):
        check(path.name,path.read_bytes())
    result={k:{s:{} for s in 'XY'} for k in 'SO'}
    raw=folder/'8924689.xlsx'
    exact(raw)
    with ZipFile(raw) as archive:
        assert sum(r.file_size for r in archive.infolist())<20_000_000
        def part(name):return XML.fromstring(archive.read('xl/'+name+'.xml'))
        sheets=part('workbook').findall('.//{*}sheet')
        assert sheets[2].get('name')=='Raw lifespan (incomplete incl)'
        strings=[''.join(z.itertext())for z in part('sharedStrings').findall('{*}si')]
        def decode(c):
            assert c.find('{*}f') is None
            v=c.findtext('{*}v')
            return strings[int(v)] if c.get('t')=='s' else v
        def sheet(k):
            rows=part('worksheets/sheet'+str(k)).findall('{*}sheetData/{*}row')
            assert [decode(c) for c in rows[0]]==['Strain','Lifespan','Healthspan','Sickspan','Censored','Excluded','Frequency']
            for r in rows[1:]:
                idx=int(r.attrib['r'])
                assert [c.attrib['r'] for c in r][:7]==[k+str(idx) for k in 'ABCDEFG']
                yield idx,tuple(decode(c) for c in r[:7])
        all_data=list(sheet(3))
        other=list(sheet(2))
        assert len(all_data)==6353 and len(other)==3688
        assert Counter(r for i,r in all_data if r[4]=='0')==Counter(r for i,r in other)
        audit=Counter()
        for i,(label,t,v,_,flag,exc,w) in all_data:
            if label not in ('N2','e1368'): continue
            assert exc=='0' and w=='1' and flag in ('0','1')
            s='X' if label=='e1368' else 'Y'
            key='flag' if flag=='1' else 'missing' if v=='NA' else 'ok'
            audit[s,key]+=1
            if key=='ok':result['S'][s][i]=(scale(t),scale(v))
        assert [audit[s,k]for s in 'XY'for k in ['flag','missing','ok']]==[677,29,768,643,10,1131]
    raw=folder/'all_spans.csv.gz'
    exact(raw)
    with gzip.open(raw,'rt') as fp:
        for i,r in enumerate(csv.DictReader(fp),2):
            if r['Experiment']!='daf2_age1_25C':continue
            s={'QZ120':'X','wildtype live 25':'Y'}[r['group']]
            assert r['Censored']=='0' and r['status']=='1'
            result['O'][s][i]=(scale(r['expansion']),scale(r['slow_age']))
    for k in 'SO':
        for s in 'XY':
            atoms=result[k][s]
            assert {i:tuple(map(round,vals)) for i,vals in atoms.items()}==normalized[k][s]
            # Numeric residues are below 1e-8 microdays.
            assert all(abs(a-round(a))<=Q(7,10**9) for row in atoms.values() for a in row)
    return result

def sgn(x,y):
    if x>=y+U and 10*x>=11*y:return 1
    if y>=x+U and 10*y>=11*x:return -1
    return 0

def gains(y):return max(y+U,Q(11,10)*y)
def lower(dat,key):
    # The same weak dual inequalities cover both unequal weights and a partial injection.
    a,b,A,B,rc=CUT[key]
    X,Y=list(dat['X'].values()),list(dat['Y'].values())
    n,m=len(X),len(Y)
    partial=key.endswith('inject')
    D=n if partial else lcm(n,m)
    dx,dy=D//n,1 if partial else D//m
    def total(z):return (z[0]+z[1]-n)*dx+(z[2]+z[3]-2*m)*dy
    tab=[]
    for k in (0,1):
        t,u=a[k],b[k]
        assert t<=u
        vals=[sum(x[k]>=q for x in X)for q in (t,u)]
        vals.append(sum(y[k]<gains(t) and gains(y[k])<=u for y in Y))
        vals.append(sum(y[k]<gains(u) for y in Y))
        tab.append(vals)
    # For x, V>=r and T>=A_T imply membership. The excluded T must be in [r,A_T).
    joint=[];counts=[]
    for u,v in (A,B):
        assert v<=u
        l=sum(x[1]>=v for x in X);r=sum(v<=x[0]<u for x in X)
        joint.append(l-r);counts.append((l,r))
    # Count lower rectangles via exact comparisons, including strict and weak boundaries.
    for j,z in enumerate(rc):
        def target(k,t):
            if j==0:return t<gains(A[k]) and gains(t)<=B[k]
            return t<gains(B[k])
        assert all(target(0,t)for t,v in Y if t<z)
        l=sum(t<z for t,v in Y)
        r=sum(v<z and not target(1,v) for t,v in Y)
        joint.append(l-r);counts.append((l,r))
    tab.append(joint)
    assert all(0<=v<=(n if j<2 else m) for a in tab for j,v in enumerate(a))
    out=tuple(map(total,tab))+(D,)
    assert out==EXPECTED[key],(key,out,tab)
    return out,tab,counts

def rows(file,head):
    with file.open() as fp:
        r=csv.reader(fp)
        assert next(r)==head.split()
        return list(r)

def link(dat,path):
    linked={s:{}for s in 'XY'}; ids={s:{} for s in 'XY'}
    for side,a,b in rows(path/'links.csv','arm T_line V_line'):
        a,b=int(a),int(b)
        assert side in 'XY' and a not in linked[side]
        t,v=dat[side][a][0],dat[side][b][1]
        assert t>=v>=0
        linked[side][a]=(t,v);ids[side][a]=b
    for s in 'XY':
        assert linked[s].keys()==dat[s].keys()
        assert sorted(ids[s].values())==sorted(dat[s])
    return linked

def values(x,y):
    i,j=sgn(x[0],y[0]),sgn(x[1],y[1])
    return i,j,min(i,j)

def balance(t,v,c,l):
    return (1-l)*c+l*Q(t+v,2)

def series(path,links,plan,d,D):
    n,m=len(links['X']),len(links['Y'])
    used=Counter()
    mat={k:values(links['X'][k[0]],links['Y'][k[1]])for k in plan}
    visits=Counter();length=0;totals=[0]*3
    with gzip.open(path/'rounds.csv.gz','rt')as fp:
        r=csv.reader(fp);head=next(r)
        X=list(map(int,head[1:]))
        assert head[0]=='round' and sorted(X)==sorted(links['X'])
        for length,row in enumerate(r,1):
            assert int(row[0])==length
            Y=list(map(int,row[1:]))
            assert len(Y)==len(set(Y))==n
            moment=[0,0,0]
            for key in zip(X,Y):
                used[key]+=1
                a,b,c=mat[key]
                moment[0]+=a;moment[1]+=b;moment[2]+=c
            z=24007*moment[2]+144489*(moment[0]+moment[1])
            if not z:assert moment[2]==0 and moment[0]+moment[1]==0
            visits[(z>0)-(z<0)]+=1
            for i in range(3):totals[i]+=moment[i]
    assert length==d and d==m//gcd(n,m) and used==plan and D==length*n
    if path.name=='S_full':
        assert visits[-1] and visits[1] and not balance(*totals,ROOT)
    return [length,*(visits[i] for i in (-1,0,1))]

def verify(folder,dat,name,repeat=True):
    key=name.removesuffix('_alt').removesuffix('_support')
    opt,tab,facts=lower(dat,key)
    path=folder/name
    both=link(dat,path)
    X,Y=both['X'],both['Y']
    n,m=len(X),len(Y)
    r,s=Counter(),Counter()
    totals=[0,0,0]
    plan=Counter()
    for line in rows(path/'pairs.csv','X_line Y_line weight'):
        i,j,w=map(int,line)
        assert w>0 and (i,j) not in plan
        plan[i,j]=w
        r[i]+=w;s[j]+=w
        for k,z in enumerate(values(X[i],Y[j])):totals[k]+=w*z
    D=sum(r.values())
    assert r==Counter({i:D//n for i in X})
    if key.endswith('full'):
        assert D==lcm(n,m)
        assert s==Counter({i:D//m for i in Y})
    else:
        assert D==n and len(s)==n and set(s.values())=={1} and s.keys()<=Y.keys()
    assert (*totals,D)==opt
    out=dict(n=n,m=m,projection=tab,counts=facts,totals=opt,occupied=len(plan),distinct_controls=len(s))
    intercept=Q(totals[2],D);mean=Q(totals[0]+totals[1],2*D)
    out.update(minimum=str(intercept),mean=str(mean),at_reference=str(balance(*totals,ROOT)/D))
    if intercept<0<mean:
        assert -intercept/(mean-intercept)==ROOT
        out['root']=str(ROOT)
    if repeat and name in ('S_full','O_full'):
        out['rounds_negative_zero_positive']=series(path,both,plan,D//n,D)
    return out

def run(folder,source,raw=None):
    dat=read_data(source)
    precise=original(raw,dat) if raw is not None else None
    answers={}
    for name in ORDERS:
        result=verify(folder,dat[name[0]],name)
        if precise is not None:
            exact=verify(folder,precise[name[0]],name,False)
            for key,v in exact.items():assert result[key]==v,(name,key)
        answers[name]=result
        print(name,result['totals'],result['at_reference'],
              result.get('rounds_negative_zero_positive',''),flush=True)
    assert len({(folder/name/'links.csv').read_bytes() for name in ORDERS if name.startswith('S_full')})==3
    assert (folder/'O_full/links.csv').read_bytes()!=(folder/'O_full_support/links.csv').read_bytes()
    assert (folder/'S_inject/links.csv').read_bytes()!=(folder/'S_inject_alt/links.csv').read_bytes()
    print('PASS: indivisible date links, all sharp lower bounds and attaining plans, both schedules.')
    if precise is not None:print('All totals and lower certificates also agree for literal public file decimals.')
    return answers

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser()
    p.add_argument('cert',type=Path)
    p.add_argument('table',type=Path)
    p.add_argument('--raw',type=Path)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    out=run(a.cert,a.table,a.raw)
    if a.out:a.out.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
