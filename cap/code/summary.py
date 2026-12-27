"""Make the three selection tables from verified match lists."""
from pathlib import Path
import sys
from verify import ROOT,verify,normalized,table,gain,N
from observed import check as verify_recorded, TASKS

def observed_rows():
    folder=ROOT/'cap/observed'
    data=normalized()
    verify_recorded(folder,data)
    x,y=data.values()
    # Show the unrestricted caps first, followed by decreasing subset size.
    for key,r,k,q in sorted(TASKS,key=lambda z:(z[3] is not None,-(z[3] or 0))):
        total=0
        for line in table(folder/(key+'.csv'),'X_line Y_line weight'):
            i,j,w=map(int,line)
            total+=w*sum(int(gain(a,b))-int(gain(b,a)) for a,b in zip(x[i],y[j]))
        assert total==580*r-741*k
        p=f'{N}/{q}' if q else f'{k}/{r}'
        val=str(total) if total>=0 else '$'+str(total)+'$'
        yield r'\texttt{'+key+'} & $'+p+'$ & '+str(r)+' & '+str(k)+' & '+val+r'\\'

def main(dest):
    (dest/'observed.tex').write_text('\n'.join(observed_rows())+'\n')
    inputs=verify(ROOT/'cap/cert',normalized())['witnesses']
    def row(items):
        return ' & '.join('$'+str(v)+'$'for v in items)+r' \\'
    lines=[]
    for code,tag in [('A','low'),('B','mid')]:
        for pos in ('left','right'):
            a=inputs[tag+'_'+pos]
            lines.append(code+' & '+row([a['cap'],a['row_units'],*a['atom_counts'],a['used']]))
    (dest/'caps.tex').write_text('\n'.join(lines)+'\n')
    out=[]
    for code in ('low_keep1130','keep1004_pairs','keep1003_pairs'):
        a=inputs[code]
        out.append(row([a['used'],a['row_units'],a['cap_units'],*a['atom_counts']]))
    (dest/'subsets.tex').write_text('\n'.join(out)+'\n')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main(Path(sys.argv[1]))
