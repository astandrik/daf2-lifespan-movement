"""Late-release upper witness. Verify using plain Python or optionally regenerate."""
from pathlib import Path
from fractions import Fraction as Q
from collections import Counter
import sys, argparse, csv

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'whole/data/input.csv'
UNIT=10**6
OUT=ROOT/'grid/latest284.csv'
CORNERS=((32914641,26974456),(39664641,32636620))
CAPS=(100*UNIT,54595012)

def baseline(cap):
    with DATA.open() as f:
        raw=[r for r in csv.DictReader(f)if r['archive']=='S']
    order=sorted([(int(r['T']),int(r['line'])) for r in raw if r['arm']=='X'and r['flagged']=='1'])
    assert len(order)==677 and order[-1][0]==54595012
    assert order[349][0]==24657454 and order[350][0]==24719954
    # The top 284, using decreasing source line as tie breaker.
    selected={key for t,key in order[-284:]}
    answers={'X':{},'Y':{}}
    for r in raw:
        s=r['arm']
        t,v,i=int(r['T']),int(r['V']),int(r['line'])
        if int(r['flagged']):
            assert t==v and t<=cap
            if s=='X':
                t=cap
                if i in selected:v=cap
        elif v<0:v=t if s=='X'else 0
        assert t>=v>=0 and i not in answers[s]
        answers[s][i]=t,v
    assert len(answers['X'])==1474 and len(answers['Y'])==1784
    return answers['X'],answers['Y']

def generate(binary,out):
    sys.path.insert(0,str(ROOT/'whole/code'))
    from transport import Transport,score
    x,y=baseline(CAPS[0])
    with Transport(binary)as tr:
        z,w=tr.solve(score(list(x.values()),list(y.values())))
    assert z==Q(-393751,1314808)
    a,b=list(x),list(y)
    with out.open('x',newline='')as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(['X_line','Y_line','weight'])
        wr.writerows((a[i],b[j],k)for i,j,k in w['plan'])

def check(path,cap):
    x,y=baseline(cap)
    a,b=CORNERS
    def g(t):return max(10*(t+UNIT),11*t)
    def hi(r,m):return all(i>=j for i,j in zip(r,m))
    def lo(r,m):return all(10*i<g(j)for i,j in zip(r,m))
    def j(r):return lo(r,a) and all(g(i)<=10*k for i,k in zip(r,b))
    def value(x,y):
        return min(int(10*t>=g(u))-int(10*u>=g(t))for t,u in zip(x,y))
    A,B,J,H=sum(hi(r,a)for r in x.values()),sum(hi(r,b)for r in x.values()),sum(map(j,y.values())),sum(lo(r,b)for r in y.values())
    assert (A,B,J,H)==(817,651,1365,1676)
    lower=892*(A+B-len(x))+737*(J+H-2*len(y))
    assert lower==-393751
    left=Counter()
    right=Counter()
    z=0
    with path.open()as f:
        read=csv.reader(f)
        assert next(read)==['X_line','Y_line','weight']
        for row in read:
            i,k,d=map(int,row)
            assert i in x and k in y and d>0
            left[i]+=d
            right[k]+=d
            sign=value(x[i],y[k])
            assert sign==hi(x[i],a)+hi(x[i],b)+j(y[k])+lo(y[k],b)-3
            z+=d*sign
    assert left==Counter({i:892 for i in x}) and right==Counter({k:737 for k in y})
    assert z==lower and sum(left.values())==1314808
    print('PASS latest 284, cap in microdays',cap,'counts',A,B,J,H,'value',Q(z,1314808))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table',nargs='?',type=Path,default=OUT)
    parser.add_argument('--generate',type=Path,metavar='PRIMAL_BINARY')
    args=parser.parse_args()
    if args.generate:generate(args.generate,args.table)
    for top in CAPS:check(args.table,top)
