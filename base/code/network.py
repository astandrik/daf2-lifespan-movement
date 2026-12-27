"""A one-commodity network for the lower value with missing endpoint links.

Prefix bounds model chronology. A nondecreasing step score in the row value
and nonincreasing in the column value permits a sparse chain of column nodes.
HiGHS only proposes a witness. All optimality checks use integers.
"""
from collections import Counter,defaultdict
from fractions import Fraction
import csv,math,json,sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.optimize import linprog
from scalar import U, groups

class Net:
    def __init__(self):
        self.b=[]
        self.arcs=[]
    def node(self,supply=0):
        self.b.append(supply)
        return len(self.b)-1
    def edge(self,i,j,cap,cost=0,lower=0):
        assert 0<=lower<=cap and i!=j
        self.arcs.append((i,j,lower,cap,cost))
    def arrays(self):
        return np.asarray(self.arcs,dtype=np.int64).T
    def validate(self,f,pi):
        fr,to,lo,hi,c=self.arrays()
        assert len(f)==len(c) and len(pi)==len(self.b)
        assert all(type(x)==int and abs(x)<10**10 for x in f+pi)
        f,pi=np.array(f,dtype=np.int64),np.array(pi,dtype=np.int64)
        assert np.all((lo<=f)&(f<=hi))
        check=np.zeros(len(pi),np.int64)
        np.add.at(check,fr,f)
        np.add.at(check,to,-f)
        assert np.array_equal(check,self.b)
        # On each bounded interval, f minimizes residual*flow.
        r=c-pi[fr]+pi[to]
        assert np.all((r<=0)|(f==lo)) and np.all((r>=0)|(f==hi))
        cost=sum(int(x)*int(y) for x,y in zip(f,c))
        dual=sum(int(x)*int(y) for x,y in zip(pi,self.b))
        dual+=sum(int(z)*int(l if z>0 else h) for z,l,h in zip(r,lo,hi))
        assert cost==dual
        return cost
    def solve(self):
        fr,to,lo,hi,c=self.arrays()
        nm=len(fr)
        A=coo_matrix((np.r_[np.ones(nm),-np.ones(nm)],(np.r_[fr,to],np.tile(np.arange(nm),2))),
                     shape=(len(self.b),nm)).tocsr()
        r=linprog(c,A_eq=A,b_eq=self.b,bounds=np.stack((lo,hi),axis=1),method='highs-ds')
        if not r.success:
            raise RuntimeError(r.message)
        f,pi=(np.rint(v).astype(np.int64).tolist() for v in (r.x,r.eqlin.marginals))
        cost=self.validate(f,pi)
        return cost,dict(f=f,pi=pi)

def build(left,right,ordered=True,matrix=None,steps=None):
    # A block is a list of records. Only univariate lists inside it will be used.
    n,m=sum(map(len,left)),sum(map(len,right))
    total=math.lcm(n,m)
    net=Net()
    def half(blocks,unit,reverse):
        d=len(blocks[0][0])
        by=[{} for _ in range(d)]
        def edge(i,j,cap,lower=0):
            if reverse:i,j=j,i
            net.edge(i,j,cap,lower=lower)
        for rows in blocks:
            marginal=[Counter(axis) for axis in zip(*rows)]
            assert len(marginal)==d and (not ordered or d==2)
            supply=len(rows)*unit
            root=net.node(-supply if reverse else supply)
            values=sorted(set().union(*marginal))
            if ordered:
                chain=[net.node() for _ in values[:-1]]+[root]
                t,v=0,0
                for h,z in enumerate(values[:-1]):
                    t+=marginal[0][z]*unit
                    v+=marginal[1][z]*unit
                    edge(chain[h+1],chain[h],v,t)
            else:
                chain=[root]*len(values)
            for h,z in enumerate(values):
                for k,c in enumerate(marginal):
                    if z in c:
                        if z not in by[k]:by[k][z]=net.node()
                        edge(chain[h],by[k][z],unit*c[z])
        return by
    X,Y=half(left,total//n,False),half(right,total//m,True)
    assert len(X)==len(Y)
    for k,(a,b) in enumerate(zip(X,Y)):
        if matrix is not None:
            for x,i in a.items():
                for y,j in b.items():
                    price=matrix[k][x,y]
                    if not isinstance(price,(int,np.integer)) or abs(int(price))>10**7:
                        raise ValueError('supply integer cost tables with |cost| at most 10^7')
                    net.edge(i,j,total,int(price))
            continue
        dest=sorted(b)
        head=[net.node() for y in dest]
        for col,y in enumerate(dest):
            net.edge(head[col],b[y],total)
            if col:
                net.edge(head[col-1],head[col],total)
        for x,i in a.items():
            for pos,price in steps(x,dest):
                if pos<len(dest):net.edge(i,head[pos],total,price)
    return net,total

def margin(x,values):
    from bisect import bisect_left,bisect_right
    # win up to floor(min(x-1,10*x/11)); losses start at ceil(max(x+1,11*x/10))
    yield 0,1
    yield bisect_right(values,min(x-U,(10*x)//11)),0
    yield bisect_left(values,max(x+U,(11*x+9)//10)),-1

def tasks(src):
    for tag in ('O','S'):
        arms=groups(src,tag)
        for unit in (['free','order','device','plate','rows'] if tag=='O' else ['free','order','rows']):
            def split(arm):
                records=defaultdict(list)
                for r in arm:
                    if r['flagged'] or r['V']<0:
                        continue
                    label= r['line'] if unit=='rows' else r.get(unit,0)
                    records[label].append((r['T'],r['V']))
                return list(records.values())
            arms2=list(map(split,arms))
            yield tag,unit,arms2,build(*arms2,ordered=unit!='free',steps=margin)

def run(src,dest,check):
    folder=dest/'network'
    folder.mkdir(exist_ok=True,parents=True)
    lines=[]
    for tag,unit,(L,R),(net,total) in tasks(src):
        path=folder/(tag+'_'+unit+'.json')
        if check:
            value=net.validate(**json.loads(path.read_text()))
        else:
            value,wit=net.solve()
            path.write_text(json.dumps(wit,separators=(',',':'))+'\n')
        lines.append([tag,unit,len(L),len(R),len(net.b),len(net.arcs),str(Fraction(value,total))])
        print(*lines[-1],round(100*value/total,6),flush=True)
    if check:
        with (dest/'network.csv').open() as f:
            assert list(csv.reader(f))[1:]==[list(map(str,row)) for row in lines]
    else:
        with (dest/'network.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow('study blocks xblocks yblocks nodes arcs value'.split())
            w.writerows(lines)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]),Path(sys.argv[2]),'--check' in sys.argv[3:])
