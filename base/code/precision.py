"""Compare exact decimal contents of the XLSX with the microday analysis.
Use rank encodings of dates and of their thresholds, never machine products
of large raw decimal numerators."""
from pathlib import Path
from fractions import Fraction as F
from check_workbook import read
from scalar import groups,included,U
from compensation import switch
from transport import linked,score,Transport
import json,sys
import numpy as np

def digit_scores(x,y,pct=10,days=1,strict=False):
    def axis(a,b):
        g=lambda u:max(u+days,F(100+pct,100)*u)
        levels=set(a)|set(b)
        ticks=sorted(levels|{g(u) for u in levels})
        pos={z:i for i,z in enumerate(ticks)}
        def to(a):
            return np.array([pos[x] for x in a]),np.array([pos[g(x)] for x in a])
        s,u=to(a)
        t,v=to(b)
        d=int(strict)
        return (s[:,None]>=v+d).astype(np.int8)-(t>=u[:,None]+d).astype(np.int8)
    return [axis([z[k] for z in x],[z[k] for z in y]) for k in range(2)]

def run(raw,table,exe,output):
    dates=read(raw,table)
    arms=groups(table,'S')
    exact=[[dates[r['line']] for r in g if not r['flagged'] and r['V']>=0] for g in arms]
    pairs=list(map(included,arms))
    assert all(t>=v for g in exact for t,v in g)
    residuals=[abs(z-F(t,U)) for g,h in zip(exact,pairs) for row,rr in zip(g,h) for z,t in zip(row,rr)]
    info=dict(changed_digits=sum(e!=0 for e in residuals),max_residual=str(max(residuals)))
    info['distinct_comparisons']=[]
    info['tie_order']=[]
    for k,g in enumerate(arms):
        x=exact[k];a=pairs[k]
        tot=np.array([z[0] for z in a])[:,None]>=np.array([z[1] for z in a])
        rank={s:j for j,s in enumerate(sorted({s for e in x for s in e}))}
        raw_order=np.array([rank[z[0]]for z in x])[:,None]>=np.array([rank[z[1]]for z in x])
        info['tie_order'].append(int((tot!=raw_order).sum()))
    with Transport(exe) as tr:
        for p,d,strict in [(10,1,False),(10,1,True),(5,1,False),(15,1,False),(20,1,False),(10,2,False),(10,3,False)]:
            records={}
            for rule in ['rows','order','same','free']:
                a,b=[linked(x,rule)for x in exact]
                i,j=[linked(x,rule)for x in pairs]
                raw1,raw2=digit_scores(a,b,p,d,strict)
                mic1,mic2=[score(i,j,d*U,p,k,strict) for k in ('T','V')]
                z,z0=np.minimum(raw1,raw2),np.minimum(mic1,mic2)
                def B(c):return str(tr.solve(c)[0])
                vals=dict(T=int((raw1!=mic1).sum()),V=int((raw2!=mic2).sum()),
                          joint=int((z!=z0).sum()),exact=B(z),rounded=B(z0))
                if p==10 and d==1 and not strict:
                    vals['Wexact']=B(np.maximum(z,0))
                    vals['Wrounded']=B(np.maximum(z0,0))
                records[rule]=vals
            if p==10 and d==1 and not strict:
                a,b=digit_scores(*exact)
                ma,mb=(score(*pairs,which=k) for k in ('T','V'))
                cell_changes=np.argwhere((a!=ma)|(b!=mb))
                info['changed_cells']=[dict(i=int(i),j=int(j),raw=[str(exact[0][i][1]),str(exact[1][j][1])],
                                       new=[int(a[i,j]),int(b[i,j])],old=[int(ma[i,j]),int(mb[i,j])])
                                       for i,j in cell_changes]
                info['exact_root']=switch(tr,a,b)['root']
                info['exact_mean']=str(tr.solve(a+b,low=-2,high=2)[0]/2)
                info['exact_independent']=str(F(int(np.minimum(a,b).sum()),a.size))
                info['exact_axes']=[str(tr.solve(z)[0]) for z in (a,b)]
                info['exact_max_loss']=[str(-tr.solve(np.minimum(z,0))[0]) for z in (a,b)]
                info['exact_aggregate']=[]
                for X,Y in [('order','rows'),('same','rows'),('rows','order'),('rows','same')]:
                    t1,t2=digit_scores(linked(exact[0],X),linked(exact[1],Y))
                    info['exact_aggregate'].append([X,Y,B(np.minimum(t1,t2)),str(tr.solve(t1+t2,low=-2,high=2)[0]/2)])
            print(p,d,strict,records['rows'],flush=True)
            info['distinct_comparisons'].append(dict(pct=p,days=d,strict=strict,modes=records))
    output.write_text(json.dumps(info,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
