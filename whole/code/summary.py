"""Derive plot data, round scores and LaTeX count tables from validated witnesses."""
from pathlib import Path
from fractions import Fraction as Q
import sys,csv,gzip,json
from verify import ORDERS,read_data,link,verify,values,ROOT,balance

def run(cert,source,dest):
    table=read_data(source)
    dest.mkdir(parents=True,exist_ok=True)
    groups={}
    results={}
    rows=[]
    cuts=[]
    for name in ORDERS:
        if name.endswith(('_alt','_support')):continue
        dat=table[name[0]]
        result=verify(cert,dat,name)
        t,v,c,D=result['totals']
        group=name[0]
        N,M=len(dat['X']),len(dat['Y'])
        typ='full' if name.endswith('full') else 'inject'
        groups[name]=result
        results[name]=dict(t=t,v=v,c=c,N=D)
        labels='Balanced' if typ=='full' else 'One round'
        rows.append(' & '.join([group,labels,*['$'+str(d)+'$'for d in (D,t,v,c)]])+r' \\')
        for title,numbers in zip([r'$T$',r'$V$',r'Min'],result['projection']):
            cuts.append(' & '.join([group,labels,title,*map(str,numbers)])+r' \\')
        if typ=='full':
            joint=link(dat,cert/name)
            pairs=[]
            with gzip.open(cert/name/'rounds.csv.gz','rt')as f:
                it=csv.reader(f)
                ids=list(map(int,next(it)[1:]))
                for r in it:
                    total=[0,0,0]
                    for i,j in zip(ids,map(int,r[1:])):
                        x,y,net=values(joint['X'][i],joint['Y'][j])
                        total[0]+=x;total[1]+=y;total[2]+=net
                    pairs.append(total)
            assert [sum(cells) for cells in zip(*pairs)]==[t,v,c]
            results[name]['rounds']=pairs
            with (dest/(group+'-rounds.csv')).open('w',newline='')as f:
                w=csv.writer(f,lineterminator='\n');w.writerow('round T V min numerator_at_S_root'.split())
                for j,(a,b,k) in enumerate(pairs,1):
                    w.writerow([j,a,b,k,24007*k+144489*(a+b)])
            chosen=ROOT if group=='S' else Q(0)
            scores=[balance(*r,chosen)*100/N for r in pairs]
            print(group,'example round range',str(chosen),float(min(scores)),float(max(scores)))
    for name,h in [('totals',rows),('cutcounts',cuts)]:
        (dest/(name+'.tex')).write_text('\n'.join(h)+'\n')
    (dest/'metrics.json').write_text(json.dumps(results,sort_keys=True,separators=(',',':'))+'\n')
    (dest/'counts.json').write_text(json.dumps(groups,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
