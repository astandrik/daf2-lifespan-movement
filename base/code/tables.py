"""Read results into LaTeX rows. No hard-coded sample sizes or estimates."""
from pathlib import Path
from fractions import Fraction as F
import csv,sys,json

src,out=map(Path,sys.argv[1:3])
# Preserve the verified displayed witness when the optimizer selects another optimum.
illustration=Path(sys.argv[3]) if len(sys.argv)>3 else src
out.mkdir(exist_ok=True,parents=True)
def table(name):
    with (src/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))
def write(key,lines):
    (out/(key+'.tex')).write_text(''.join(' & '.join(l)+r' \\'+'\n' for l in lines))
def fmt(val):
    return f'{100*float(F(val)):+.2f}'
def txt(val):
    return '$'+fmt(val)+'$'
names={'O':'Oswal','S':'Statzer'}
write('flow',[[names[r['archive']],r'\daf' if r['arm']=='X' else 'Control',*[r[k] for k in ('listed','flagged','missV','complete','zeroV')]] for r in table('flow')])
op={(r['study'],r['rule']):r for r in table('optima')}
one={(r['study'],r['endpoint']):r for r in table('separate')}
sm={r['study']:r for r in table('summary')}
def sides(label,fn):
    return [label]+[fn(tag) for tag in ('O','S')]
def span(tag,key):
    return '$['+fmt(op[tag,key]['B'])+',\\,'+fmt(op[tag,'same']['B'])+']$'
write('contrasts',[
    sides('Lifespan alone, $b_T$',lambda t:txt(one[t,'T']['B'])),
    sides('Movement alone, $b_V$',lambda t:txt(one[t,'V']['B'])),
    sides('Independent draws',lambda t:txt(sm[t]['independent'])),
    sides('Recorded links, $B$',lambda t:txt(op[t,'rows']['B'])),
    sides('Recorded links, $W_0$',lambda t:f"{100*float(F(op[t,'rows']['W'])):.2f}"+r'\%'),
    sides('Lists only',lambda t:span(t,'free')),
    sides(r'Lists with $V\le T$',lambda t:span(t,'order'))])
def margin(label,study,mode):
    rows=[r for r in table('rules') if r['study']==study and r['rule']==mode and r['strict']=='0']
    assert [(int(r['pct']),int(r['days']))for r in rows]==[(5,1),(10,1),(15,1),(20,1),(10,2),(10,3)]
    return [label]+[txt(r['B'])for r in rows]
write('margins',[margin('O lower','O','order'),margin('S upper','S','same')])
ag={(r['study'],r['variable'],r['rule']):r for r in table('aggregation')}
write('aggregation',[[tag,arm]+[txt(ag[tag,arm,rule][score])for score in ('min','mean')
    for rule in ('order','rows','same')] for tag in ('O','S') for arm in ('X','Y')])
write('counts',[[tag,key]+[op[tag,key][k]for k in ('A','Bcount','J','H')]+[txt(op[tag,key]['B'])] for tag in ('O','S') for key in ('rows','order','same','free')])
write('pieces',[[r['study'],'$['+r['left']+',\\,'+r['right']+']$']+
    ['$'+r[k]+'$' for k in ('intercept','slope')] for r in table('path')])

signed={}
scales=[]
for tag in ('O','S'):
    q=json.loads((illustration/'chronology'/(tag+'.json')).read_text())
    signed[tag]=[sum(row[-1] for row in rows) for rows in q['groups']]
    assert sum(signed[tag])==q['total']
    scales.append(r'\newcommand{\den'+tag+'}{'+format(q['total'],',')+'}')
(out/'scales.tex').write_text('\n'.join(scales)+'\n')
write('classes',[['$'+str(k-1)+'$']+[str(v)for key in ('O','S') for v in signed[key][3*k:3*k+3]] for k in range(3)])
