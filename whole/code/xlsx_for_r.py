"""Independent reader for the R check. Read by sheet name using openpyxl."""
import sys,csv
from pathlib import Path
from openpyxl import load_workbook
from collections import Counter
from hashlib import sha256

if not __debug__:raise RuntimeError('enable assertions')
src=Path(sys.argv[1])
assert sha256(src.read_bytes()).hexdigest()=='643807d9c8676edf72e9debdae5302ea4fb4c3bc33dd130fc27bdcb89987bc23'
wb=load_workbook(src,read_only=True,data_only=False,keep_links=False)
def sheet(k):
    it=wb['Raw lifespan (incomplete '+k+')'].values
    assert next(it)==('Strain','Lifespan','Healthspan','Sickspan','Censored','Excluded','Frequency')
    return list(it)
full=sheet('incl')
short=sheet('excl')
assert Counter(short)==Counter(t for t in full if not t[4])
with Path(sys.argv[2]).open('w',newline='')as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['line','strain','T','V','flag'])
    for i,(name,t,v,sick,flag,exc,weight)in enumerate(full,2):
        if name in ('e1368','N2'):
            assert weight==1 and exc==0
            out.writerow([i,name,t,v,flag])
wb.close()
print('S source rows',len(full),'unflagged',len(short))
