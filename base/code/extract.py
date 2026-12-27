"""Independent raw-file extraction. Time is integer microdays throughout."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv, gzip, sys
from openpyxl import load_workbook
from fetch import check, PIN
U = 1_000_000

def ticks(value):
    if value=='NA':
        return -1
    y = U * Decimal(str(value))
    assert y>=0 and y==int(y),value
    return int(y)

def statzer(book):
    wb = load_workbook(book, read_only=True, data_only=False, keep_links=False)
    heading = ('Strain','Lifespan','Healthspan','Sickspan','Censored','Excluded','Frequency')
    def read(suffix):
        stream=wb[f'Raw lifespan (incomplete {suffix})'].values
        assert next(stream)==heading
        for strain,t,v,sick,c,e,f in stream:
            assert e==0 and f==1 and c in (0,1)
            T,V=ticks(t),ticks(v)
            assert T>0
            if not c:
                if V==-1:
                    assert v==sick=='NA'
                else:
                    assert V<=T and abs((T-V)/U - float(sick))<1e-9
            yield strain,T,V,c
    full=list(read('incl'))
    sub=list(read('excl'))
    wb.close()
    assert Counter(sub)==Counter(r for r in full if not r[3])
    assert len(full)==6353 and len(sub)==3688
    assert sum(r[2]<0 for r in sub)==88
    for idx,(key,t,v,c) in enumerate(full,2):
        if key in ('e1368','N2'):
            yield ('S','X' if key=='e1368' else 'Y',idx,t,v,c,-1,0,0)

def oswal(gzip_file):
    plates,devices={},{}
    with gzip.open(gzip_file,'rt',encoding='utf-8') as fh:
        dat=list(csv.DictReader(fh))
    assert len(dat)==len({r['e_wrm'] for r in dat})==23585
    for idx,r in enumerate(dat,2):
        if r['Experiment']!='daf2_age1_25C':
            continue
        key=r['group']
        assert key in ('QZ120','wildtype live 25')
        assert r['control']==str(int(key!='QZ120'))
        assert r['temperature']=='25' and r['food']=='Live'
        assert r['status']=='1' and r['Censored']=='0'
        t,v,m=(ticks(r[k]) for k in ('expansion','slow_age','movement_cessation'))
        assert 0<=v<=t and t>0
        device=devices.setdefault(r['Device'],len(devices)+1)
        plate=plates.setdefault((device,r['Plate.Name']),len(plates)+1)
        yield ('O','X' if key=='QZ120' else 'Y',idx,t,v,0,m,device,plate)

def write(out,name,header,rows):
    with (out/name).open('w',newline='') as dst:
        fmt=csv.writer(dst,lineterminator='\n')
        fmt.writerow(header.split())
        fmt.writerows(rows)

def extract(folder,dest):
    for name in PIN:
        check(name,(folder/name).read_bytes())
    rows=list(oswal(folder/'all_spans.csv.gz')) + list(statzer(folder/'8924689.xlsx'))
    dest.mkdir(exist_ok=True,parents=True)
    write(dest,'input.csv','archive arm line T V flagged movement device plate',rows)
    table=[]
    for study,arm in (('O','X'),('O','Y'),('S','X'),('S','Y')):
        group=[r for r in rows if r[:2]==(study,arm)]
        flag=[r for r in group if r[5]]
        ok=[r for r in group if not r[5] and r[4]>=0]
        miss=[r for r in group if not r[5] and r[4]<0]
        eq=sum(r[3]==r[4] for r in flag)
        print(study,arm,'flagged with T=V',eq,'other flagged',len(flag)-eq)
        assert len(flag)+len(miss)+len(ok)==len(group)
        table.append([study,arm,len(group),len(flag),len(miss),len(ok),
                    sum(r[4]==0 for r in ok),len({(r[3],r[4]) for r in ok}),
                    len({r[7] for r in ok if r[7]}),len({r[8] for r in ok if r[8]}),
                    sum(not (r[4]<=r[6]<=r[3]) for r in ok if r[6]>=0)])
    write(dest,'flow.csv','archive arm listed flagged missV complete zeroV distinct devices plates alt_bad',table)
    return rows

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
