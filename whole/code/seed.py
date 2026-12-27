"""Build whole-row search inputs from source lists and scalar cuts."""
import sys
from math import lcm
from case import extract, backward, labels, CORNERS
def start(source,tag):
    a,b=extract(source,tag[0])
    z=lcm(len(a),len(b))
    partial=tag.endswith('I')
    role=(len(a)+1,len(b),1,1) if partial else (len(a),len(b),z//len(a),z//len(b))
    print(*role,*CORNERS[tag][2],*CORNERS[tag][3])
    for g,side in [(a,True),(b,False)]:
        seq=backward(g)
        for j,q in zip(seq,labels(g,seq,tag,side)):
            print(*q,j)
        if partial and side:print(0,0,0,0,0,-1)
if __name__=='__main__':start(sys.argv[1],sys.argv[2])
