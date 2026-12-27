"""Build candidate search on tight edges for all prescribed inclusion bounds."""
import math,sys,csv
from pathlib import Path
from fractions import Fraction as Q
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'whole/code'))
from case import extract,backward,labels,CORNERS

def setup(src,which,init='greedy'):
    X,Y=extract(src,'S')
    if init=='greedy':seq=[backward(g)for g in [X,Y]]
    else:
        with Path(init).open() as f:d={(r['arm'],int(r['T_line'])):int(r['V_line'])for r in csv.DictReader(f)}
        seq=[]
        for arm,g in zip('XY',(X,Y)):
            ids={i:j for j,(t,v,i)in enumerate(g)}
            seq.append([ids[d[arm,i]] for t,v,i in g])
    print(len(which))
    for a in which:
        theta=Q(a)
        n,m=len(X),len(Y)
        assert Q(n,m)<=theta<=1
        dx,dy=theta.denominator,theta.numerator
        slack=dy*m-dx*n
        v=((25407454,30682789) if 63*dy<=47*dx else
           (26261678,31740787) if 13*dy<=11*dx else (26349456,31928345))
        CORNERS['cap']=((32824120,v[0]),(39664641,v[1]),(31331308,30682789),(39664641,38331308))
        print(n+int(slack>0),m,dx,dy,*CORNERS['cap'][2],*CORNERS['cap'][3])
        for g,left,order in zip((X,Y),(True,False),seq):
            priced=labels(g,order,'cap',left)
            assert sum(r[4]for r in priced)==(-113 if left else -398)
            for j,row in zip(order,priced):print(*row,j)
            if slack and left:print(0,0,0,0,0,-1)

if __name__=='__main__':setup(sys.argv[1],sys.argv[2].split(','),*sys.argv[3:])
