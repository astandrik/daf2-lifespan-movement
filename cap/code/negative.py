"""Adversarial tests use only temporary copies of the small new tables."""
from pathlib import Path
import csv, tempfile, shutil
from verify import ROOT,normalized,verify

def main():
    dat=normalized()
    src=ROOT/'cap/cert'
    verify(src,dat)
    for kind in ('repeat','missing','oversize','wrong_control','new_links','swap'):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/'data'
            shutil.copytree(src,d)
            f=d/'low'/'left.csv'
            if kind in ('repeat','missing','new_links'):f=d/'mid'/'links.csv'
            if kind=='new_links':
                shutil.copyfile(src/'low/links.csv',f)
            else:
                with f.open() as inp:lines=list(csv.reader(inp))
                if kind=='repeat':lines[1][2]=lines[2][2]
                elif kind=='missing':lines.pop()
                elif kind=='oversize':lines[1][2]=str(int(lines[1][2])+1)
                elif kind=='wrong_control':lines[1][1]='0'
                elif kind=='swap':
                    # A 2x2 cycle keeps every row and column mass. Find one
                    # increasing the score, with no preexisting crossed edges.
                    from verify import check_links,gain
                    g=check_links(dat,d/'low')
                    a,b=g.values()
                    edges={(int(t),int(v)) for t,v,k in lines[1:]}
                    i,j=map(int,lines[1][:2])
                    def sig(x,y):
                        l,r=a[x][0],b[y][0]
                        return int(gain(l,r))-int(gain(r,l))
                    for row in lines[2:]:
                        k,l,z=map(int,row)
                        if (i,l) in edges or (k,j) in edges:continue
                        if sig(i,l)+sig(k,j)==sig(i,j)+sig(k,l):continue
                        row[2]=str(z-1)
                        lines[1][2]=str(int(lines[1][2])-1)
                        lines.extend([[str(i),str(l),'1'],[str(k),str(j),'1']])
                        lines=[w for w in lines if w[-1]!='0']
                        break
                    else:raise RuntimeError('no objective corruption found')
                with f.open('w',newline='')as out:csv.writer(out).writerows(lines)
            try:verify(d,dat)
            except AssertionError:print('Rejected',kind)
            else:raise ValueError('Missed '+kind)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main()
