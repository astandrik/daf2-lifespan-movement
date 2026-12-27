"""Check the new reader's five-record illustration independently."""
from itertools import permutations,product
from collections import Counter
from fractions import Fraction as F

def score(x,y):
    def indicator(a,b):
        return int(10*a>=11*b and a>=b+1)-int(10*b>=11*a and b>=a+1)
    a,b=map(indicator,x,y)
    return min(a,b),a+b

def metrics(plan):
    z=[score(x,y) for x,y in plan]
    return tuple(map(sum,zip(*z)))

def test():
    # The controls with tied death times are indistinguishable as vectors
    # up to row ordering. Choose one ordering of the two equal T records.
    records=[((7,3),(8,6)),((7,6),(8,1)),((7,6),(8,2)),
             ((9,3),(3,2)),((9,3),(8,6)),((9,6),(3,1))]
    assert all(t>=v for row in records for t,v in row)
    for j,k in enumerate(([7,9],[3,6],[3,8,8],[1,2,6])):
        a=[row[j//2][j%2] for row in records]
        assert sorted(a)==sorted(k*(3 if j<2 else 2))
    assert metrics(records)==(-2,2)
    choices=list(set(permutations((0,0,1,1,2,2))))
    assert len(choices)==90
    counts=Counter()
    for v,w in product([(3,6),(6,3)],[(1,2,6),(2,1,6)]):
        x=list(zip([7,9],v))*3
        y=list(zip([3,8,8],w))
        for p in choices:
            obj=metrics([(r,y[k])for r,k in zip(x,p)])
            counts[obj]+=1
    best={z for z in counts if not any(k!=z and k[0]<=z[0] and k[1]<=z[1] for k in counts)}
    assert best=={(-2,3),(0,2)}
    assert sum(counts.values())==360
    assert 0<F(4,7)<F(2,3)
    print('Five records. Checked 360 matchings. Frontier',sorted(best),'roots 4/7 versus 2/3.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    test()
