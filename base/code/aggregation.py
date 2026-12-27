"""Hold the opposite arm at its recorded rows. Change only one arm's linkage."""
from pathlib import Path
import sys,json
from scalar import included,groups
from transport import score,Transport,linked
from replay import save

def run(src,exe,dest):
    output=dest/'aggregation'
    output.mkdir(exist_ok=True)
    rows=[]
    with Transport(exe) as tr:
        for tag in ['O','S']:
            X,Y=map(included,groups(src,tag))
            for which in ['X','Y']:
                for mode in ('order','rows','same'):
                    if mode=='rows' and which=='Y':
                        result=base
                    else:
                        x=linked(X,mode if which=='X' else 'rows')
                        y=linked(Y,mode if which=='Y' else 'rows')
                        c1,c2=[score(x,y,which=k) for k in ('T','V')]
                        net,p=tr.solve(score(x,y))
                        mean,q=tr.solve(c1+c2,low=-2,high=2)
                        result=[net,mean/2]
                        if mode=='rows':base=result
                        key=tag+'_'+('base' if mode=='rows' else which+'_'+mode)
                        (output/(key+'.json')).write_text(json.dumps(dict(net=p,twiceMean=q),separators=(',',':'))+'\n')
                    rows.append([tag,which,mode,*result])
                    print(tag,which,mode,*[round(float(z)*100,4) for z in result])
    save(dest,'aggregation.csv','study variable rule min mean',rows)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
