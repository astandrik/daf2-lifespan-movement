"""Read the archived worksheet cell XML, independent of openpyxl.
This verifier is tied to one *version* of Table S1; it never evaluates formulae.
"""
from zipfile import ZipFile
from pathlib import Path
from fractions import Fraction
from collections import Counter
import csv,sys,xml.etree.ElementTree as ET
from fetch import check

def read(source,table):
    errors=[]
    exact={}
    path=source/'8924689.xlsx'
    check(path.name,path.read_bytes())
    with ZipFile(path) as z:
        assert sum(e.file_size for e in z.infolist())<20_000_000
        def xml(name):return ET.fromstring(z.read('xl/'+name+'.xml'))
        sheets=xml('workbook').findall('.//{*}sheet')
        assert sheets[2].attrib['name']=='Raw lifespan (incomplete incl)'
        words=[''.join(k.itertext()) for k in xml('sharedStrings').findall('{*}si')]
        def decode(ix):
            rows=xml('worksheets/sheet'+str(ix))
            for row in rows.findall('{*}sheetData/{*}row'):
                n=int(row.attrib['r'])
                data={}
                for cell in row:
                    ident=cell.get('r')
                    if ident not in [k+str(n) for k in 'ABCDEFG']:continue
                    assert cell.find('{*}f') is None
                    v=cell.findtext('{*}v')
                    data[ident[0]]=words[int(v)] if cell.get('t')=='s' else v
                assert set(data)==set('ABCDEFG')
                vals=tuple(data[k] for k in 'ABCDEFG')
                if n==1:
                    assert vals==('Strain','Lifespan','Healthspan','Sickspan','Censored','Excluded','Frequency')
                    continue
                assert data['F']=='0' and data['G']=='1'
                yield n,vals
        def scaled(value):
            if value=='NA':return -1
            t=Fraction(value)*10**6
            if t.denominator!=1:errors.append(abs(t-round(t)))
            assert abs(t-round(t))<=Fraction(7,10**9)
            return round(t)
        def primary(ix):
            for n,(label,t,v,sick,c,_,_) in decode(ix):
                if ix==3 and label in ('N2','e1368'):
                    exact[n]=(Fraction(t),Fraction(v) if v!='NA' else None)
                yield n,(label,scaled(t),scaled(v),int(c))
        all_rows=list(primary(3))
        print('Residual count all groups, full sheet',len(errors),'max residual in days',max(errors)/10**6)
        reduced=list(primary(2))
        assert Counter(r for _,r in all_rows if not r[-1])==Counter(r for _,r in reduced)
        expect=Counter((n,'X' if k=='e1368' else 'Y',t,v,c)
                    for n,(k,t,v,c) in all_rows if k in ('e1368','N2'))
    with table.open() as f:
        have=Counter((int(r['line']),r['arm'],int(r['T']),int(r['V']),int(r['flagged']))
                     for r in csv.DictReader(f) if r['archive']=='S')
    assert have==expect and sum(have.values())==3258
    print('Direct XML identity check passed',sum(have.values()),'records in the two study groups')
    print('Counters agree for',len(reduced),'unflagged entries in both worksheets')
    return exact

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    read(*map(Path,sys.argv[1:]))
