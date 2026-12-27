"""Replay with data on disk and no network. Use a new output directory."""
from pathlib import Path
from hashlib import sha256
import subprocess as sp
import json,os,shutil,sys,argparse,time

def run(a):
    code=Path(__file__).resolve().parent
    src=code.parent
    dat=src/'data'/'input.csv'
    raw=a.raw.resolve(strict=True)
    dest=a.out.resolve()
    if dest.exists():raise FileExistsError('Use a new destination')
    dest.mkdir(parents=True,mode=0o700)
    temp=dest/'tmp'
    temp.mkdir()
    env=dict(os.environ,TMPDIR=str(temp),OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
             OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',
             PYTHONNOUSERSITE='1')
    env.pop('PYTHONPATH',None)
    assert sha256(dat.read_bytes()).hexdigest()=='92b88ec31ef48f6a82a7f369be9b9ebb5418d163a1cc7b2067f2a77bf08a2e18'
    def start(label,cmd,stdin=None,out=None):
        print('>>',label,flush=True)
        t=time.monotonic()
        p=sp.run(cmd,env=env,cwd=dest,stdin=stdin,text=True,capture_output=True,timeout=480)
        if out is not None:out.write_text(p.stdout)
        if p.returncode!=0:
            raise RuntimeError(label+'\n'+p.stdout[-600:]+'\n'+p.stderr[-1100:])
        line=(p.stdout if out is None else p.stderr).strip().splitlines()
        print((line[-1] if line else 'OK')[:160],round(time.monotonic()-t,2),'seconds',flush=True)
    def py(name,*args,exe=sys.executable,out=None):
        start(name,[exe,'-B',code/(name+'.py'),*args],out=out)
    def verify(d,label):
        print('Independent checks of',label,flush=True)
        py('verify',d,dat,'--raw',raw,'--out',dest/(label+'.json'))
        py('censor_check',d/'censored',dat)
        py('recorded_check',d/'recorded',dat)
        start('R check',[a.rscript,'--vanilla',code/'independent.R',d,temp/'r.csv',raw/'all_spans.csv.gz'])
        start('R censoring',[a.rscript,'--vanilla',code/'censor_check.R',d/'censored',temp/'r.csv'])
    saved=src/'cert'
    py('xlsx_for_r',raw/'8924689.xlsx',temp/'r.csv',exe=a.xlsx_python)
    verify(saved,'saved')
    py('negative',saved,dat)
    py('weak')
    py('counterexample')
    py('referee_example')
    py('review_checks',saved,dat)
    py('summary',saved,dat,dest/'tables')
    py('reader',dest/'tables',dest/'rounds.html')
    if a.lean_sdk:
        sdk=a.lean_sdk.resolve(strict=True)
        py('lean_audit',sdk)
        py('lean_negative',sdk)
    if a.search:
        out=dest/'cert'
        out.mkdir()
        for name in ('find','primal'):
            start('compile '+name,[a.compiler,'-std=c++17','-O3','-Wall','-Wextra',
                                   '-pedantic',code/(name+'.cpp'),'-o',temp/name])
        for study,seed,key in [('S',741,'S_full'),('S',13,'S_full_alt'),
                                 ('O',2,'O_full'),('OI',3,'O_inject')]:
            ini=temp/(study+'.input')
            if not ini.exists():py('seed',dat,study,out=ini)
            trace=temp/key
            with ini.open()as inp:
                start('search '+key,[temp/'find',str(seed),'800000',trace],stdin=inp)
            data=temp/(key+'.txt')
            if data.read_text().splitlines()[0]!='0':
                raise ValueError('no verified search hit on this platform; check the saved plan')
            py('export',dat,data,out,key)
        py('support',dat.parent,out)
        py('injection',dat,out,temp)
        py('rounds',out)
        py('censor',dat,temp/'primal',out/'censored')
        py('recorded',dat,temp/'primal',out/'recorded')
        py('censor_limits',dat,temp/'primal',out/'censored')
        verify(out,'generated')
        j,k=(json.loads((dest/(name+'.json')).read_text()) for name in ('saved','generated'))
        assert set(j)==set(k)
        for key in j:
            for f in ('projection','counts','totals','minimum','mean','at_reference','distinct_controls'):
                assert j[key][f]==k[key][f]
        items=sorted(p.relative_to(saved)for p in saved.rglob('*') if p.is_file())
        assert items==sorted(p.relative_to(out) for p in out.rglob('*') if p.is_file())
        match=sum((saved/k).read_bytes()==(out/k).read_bytes() for k in items)
        print('Identical objective values. Identical files',match,'/',len(items),flush=True)
    print('PASS',flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--raw',required=True,type=Path)
    p.add_argument('--xlsx-python',default=sys.executable)
    p.add_argument('--lean-sdk',type=Path)
    p.add_argument('--rscript',default='Rscript')
    p.add_argument('--compiler',default='c++')
    p.add_argument('--search',action='store_true')
    run(p.parse_args())
