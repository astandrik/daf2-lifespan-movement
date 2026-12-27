"""Export whole links and rational match tables from candidate traces.
Optional fresh searches create a new tree and require a C++17 compiler.
All verification is independent of these searches. See verify.py.
"""
from pathlib import Path
import csv, math, argparse, sys, subprocess as sp, io
from contextlib import redirect_stdout
from inputs import setup
from case import extract, backward, labels, CORNERS
from export import write

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=ROOT/'whole/data/input.csv'
X,Y=extract(SOURCE,'S')
N=len(X)
M=len(Y)
assert (N,M)==(768,1131)

def decode(file):
    lines=file.read_text().splitlines()
    if not lines or lines[0]!='0':
        raise ValueError('Heuristic failed. Verify archived witnesses separately.')
    p,r=[list(map(int,a.split())) for a in lines[1:3]]
    if len(p)==N+1 and p[-1]==-1:p.pop()
    assert sorted(p)==list(range(N))
    return p,r,[tuple(map(int,l.split())) for l in lines[3:]]

def save(out,slot,table,p,r,edges):
    assert sorted(r)==list(range(M))
    folder=out/slot
    folder.mkdir(exist_ok=True)
    rows=sorted((side,g[i][2],g[j][2])for side,g,perm in zip('XY',(X,Y),(p,r))for i,j in enumerate(perm))
    assert all(g[i][0]>=g[j][1] for g,perm in zip((X,Y),(p,r))for i,j in enumerate(perm))
    f=folder/'links.csv'
    if f.exists():
        with f.open() as src:
            got=[(s,int(a),int(b)) for s,a,b in list(csv.reader(src))[1:]]
        assert got==rows
    else:write(f,'arm T_line V_line',rows)
    assert all(0<=i<=N and 0<=j<M and w>0 for i,j,w in edges)
    pairs=sorted((X[i][2],Y[j][2],w)for i,j,w in edges if i<N)
    write(folder/(table+'.csv'),'X_line Y_line weight',pairs)

def export(traces,out):
    out.mkdir()
    for key in ['low','mid']:
        for j,name in enumerate(['left','right']):
            p,r,edges=decode(traces/(key+'-'+str(j)+'.txt'))
            save(out,key,name,p,r,edges)
    # Control 427 has its original V in both low-cap witnesses.
    oldp,oldr,_=decode(traces/'low-0.txt')
    p,r,edges=decode(traces/'keep1130.txt')
    drop=next(i for i,z in enumerate(Y)if z[2]==427)
    assert oldr[drop]==drop and p==oldp and r==oldr[:drop]+oldr[drop+1:]
    save(out,'low','keep1130',p,oldr,[(i,j+int(j>=drop),w)for i,j,w in edges])
    # Omit the earliest original source rows as pairs. Keep exactly their
    # source links in the full certificate. The others may be relinked.
    for q in [1003,1004]:
        p,r,edges=decode(traces/('keep'+str(q)+'.txt'))
        assert sorted(r)==list(range(q))
        r=list(range(M-q))+[M-q+j for j in r]
        save(out,'keep'+str(q),'pairs',p,r,[(i,j+M-q,w)for i,j,w in edges])

def fixed(q):
    CORNERS['D']=((32824120,26261678),(39664641,31740787),
                  (31331308,30682789),(39664641,38331308))
    ys=Y[-q:]
    z=math.lcm(N,q)
    print(N,q,z//N,z//q,*CORNERS['D'][2],*CORNERS['D'][3])
    for g,side in [(X,True),(ys,False)]:
        p=backward(g)
        for row,j in zip(labels(g,p,'D',side),p):print(*row,j)

def search(work,compiler):
    def compile_solver(name,file):
        sp.run([compiler,'-std=c++17','-O3','-Wall','-Wextra','-pedantic',file,
                '-o',work/name],check=True,timeout=100)
    compile_solver('common',HERE/'joint.cpp')
    compile_solver('single',ROOT/'whole/code/find.cpp')
    def run(name,cmd,content,seed,limit):
        with (work/(name+'.log')).open('w') as f:
            sp.run([work/cmd,str(seed),str(limit),work/name],
                   input=content,text=True,stderr=f,check=True,timeout=240)
        print('Candidate search',name,flush=True)
    for name,interval,start,seed,limit in [
        ('low',('256/377','47/63'),ROOT/'whole/cert/S_full_support/links.csv',124,450000),
        ('mid',('47/63','11/13'),'greedy',741,110000)]:
        with io.StringIO() as output:
            with redirect_stdout(output):setup(SOURCE,interval,start)
            run(name,'common',output.getvalue(),seed,limit)
    for q in [1003,1004]:
        with io.StringIO() as output:
            with redirect_stdout(output):fixed(q)
            run('keep'+str(q),'single',output.getvalue(),741,160000)
    p,r,_=decode(work/'low-0.txt')
    with io.StringIO() as output:
        with redirect_stdout(output):
            print(N,M-1,565,384,*CORNERS['S'][2],*CORNERS['S'][3])
            for g,order,side in [(X,p,True),(Y,r,False)]:
                for i,(row,j)in enumerate(zip(labels(g,order,'S',side),order)):
                    if side or g[i][2]!=427:print(*row,j)
        run('keep1130','single',output.getvalue(),74,0)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--compiler',default='c++')
    args=ap.parse_args()
    dest=args.dest.resolve()
    dest.mkdir(mode=0o700,parents=True)
    search(dest,args.compiler)
    export(dest,dest/'cert')
    sp.run([sys.executable,'-B',HERE/'verify.py',dest/'cert'],check=True)
