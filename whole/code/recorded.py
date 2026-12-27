"""A one-round adverse pairing does not require relinking of the original records."""
from case import extract
from transport import score,Transport
from pathlib import Path
import numpy as np
import csv,json,sys

def run(src,exe,dest):
    dest.mkdir(exist_ok=True,parents=True)
    X,Y=extract(src,'S')
    n,m=len(X),len(Y)
    t,v=[score(X,Y,which=s).astype(np.int64) for s in 'TV']
    c=np.minimum(t,v)
    h=t+v
    with Transport(exe) as opt:
        for label,mat in (('mean',h),('min',c)):
            costs=np.vstack([mat,np.zeros((1,m),dtype=np.int64)])
            val,w=opt.solve(costs,[1]*n+[m-n],[1]*m,low=-2,high=2)
            out=[]
            for i,j,z in w['plan']:
                assert z==1
                if i<n:out.append((X[i][2],Y[j][2]))
            assert len(out)==n and len(set(j for i,j in out))==n
            with (dest/(label+'.csv')).open('w')as fh:
                lines=csv.writer(fh,lineterminator='\n')
                lines.writerow(['X_line','Y_line'])
                lines.writerows(sorted(out))
            u0=w['u'][-1]
            proof=dict(X={r[2]:u-u0 for r,u in zip(X,w['u'])},
                       Y={r[2]:v+u0 for r,v in zip(Y,w['v'])})
            assert max(proof['Y'].values())<=0
            (dest/(label+'.json')).write_text(json.dumps(proof,separators=(',',':'),sort_keys=True)+'\n')
            print(label,'numerator',val*m,'balance',val*m/(n*(1+(label=='mean'))),flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
