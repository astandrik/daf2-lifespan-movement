"""Negative controls for the solver-free verifier. Mutate temporary copies only."""
from pathlib import Path
import csv,sys,shutil,json
from tempfile import TemporaryDirectory
from verify import read_data,verify
from censor_check import validate,recover

def damage(path,field,change):
    with path.open() as f: records=list(csv.reader(f))
    idx=records[0].index(field)
    change(records,idx)
    with path.open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(records)

def test(cert,source):
    arms=read_data(source)['S']
    def replace(v,k):
        v[1][k]=v[2][k]
    def mass(v,k):
        v[1][k]=str(1+int(v[1][k]))
    def illegal(v,k):
        # Swap V labels so each label still occurs exactly once.
        h=next(i for i,z in enumerate(v) if i and z[0]=='X' and
               arms['X'][int(z[k])][1]>arms['X'][int(v[1][1])][0])
        v[1][k],v[h][k]=v[h][k],v[1][k]
    def suboptimal(v,k):
        # Keep both marginals and use a strict transportation switch.
        used={(r[0],r[1]) for r in v[1:]}
        for h in range(2,len(v)):
            i,j,u=v[1];a,b,w=v[h]
            if (i,b)in used or (a,j)in used:continue
            from verify import link,values
            xy=link(arms,cert/'S_full')
            val=lambda p,q:values(xy['X'][int(p)],xy['Y'][int(q)])
            lhs=val(i,j);rhs=val(a,b)
            one=val(i,b);two=val(a,j)
            if any(x+y>r+s for x,y,r,s in zip(one,two,lhs,rhs)):
                t=min(int(u),int(w))
                v[1][2]=str(int(u)-t);v[h][2]=str(int(w)-t)
                v[:]=[r for r in v if r[2]!='0']+[[i,b,str(t)],[a,j,str(t)]]
                return
        raise ValueError('no test switch')
    for label,name,f,k,fn in [
        ('duplicate V','S_full','links','V_line',replace),
        ('chronology','S_full','links','V_line',illegal),
        ('unbalanced plan','S_full','pairs','weight',mass),
        ('suboptimal with exact marginals','S_full','pairs','weight',suboptimal),
        ('reused control','S_inject','pairs','Y_line',replace)]:
        with TemporaryDirectory() as tmp:
            dest=Path(tmp)
            shutil.copytree(cert/name,dest/name)
            damage(dest/name/(f+'.csv'),k,fn)
            try:verify(dest,arms,name,False)
            except AssertionError:print('Rejected',label)
            else:raise AssertionError(label)
    with source.open()as fp:raw=[r for r in csv.DictReader(fp)if r['archive']=='S']
    case=json.loads((cert/'censored/high-284.json').read_text())
    x,y=recover(raw,284,True)
    good=validate(case,x,y)
    assert good>0
    case['u'][2]+=1
    try:validate(case,x,y)
    except AssertionError:print('Rejected altered sensitivity price')
    else:raise AssertionError('altered price')
    print('Six negative controls passed')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    test(*map(Path,sys.argv[1:]))
