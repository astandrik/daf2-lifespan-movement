"""Rebuild the displayed tables, ten figures, round explorer and complete PDF.
Use the saved witnesses. All outputs go into a new, empty directory.
"""
from pathlib import Path
from hashlib import sha256
import subprocess as sp
import shutil,sys,os,argparse
HOME=Path(__file__).resolve().parents[1]

def main(args):
    dest=args.dest.resolve()
    dest.mkdir(parents=True,mode=0o700)
    pap=dest/'paper'
    figs=pap/'figs'
    figs.mkdir(parents=True)
    tmp=dest/'tmp'
    tmp.mkdir()
    env=dict(os.environ,TMPDIR=str(tmp),MPLCONFIGDIR=str(tmp/'mpl'),MPLBACKEND='Agg',
             SOURCE_DATE_EPOCH='1798394400',PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1',
             OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
             MKL_NUM_THREADS='1')
    env.pop('PYTHONPATH',None)
    def execute(command,cwd=HOME):
        run=sp.run(command,cwd=cwd,env=env,text=True,capture_output=True,timeout=240)
        output=run.stdout+run.stderr
        if run.returncode:raise RuntimeError(output[-2600:])
        return output
    def py(name,*pos):return execute([sys.executable,'-B',name,*pos])
    def digest(f):return sha256(f.read_bytes()).hexdigest()
    for f in (HOME/'paper').glob('*.tex'):shutil.copyfile(f,pap/f.name)
    for file in ['main.py','whole.py','orx_figstyle.py','ORX-LICENSE.txt']:
        shutil.copyfile(HOME/'paper/figs'/file,figs/file)
    tab=pap/'tables'
    py('base/code/tables.py','base/cert',tab,'base/cert')
    py('whole/code/summary.py','whole/cert','whole/data/input.csv',tab)
    py('cap/code/summary.py',tab)
    assert {f.name for f in tab.iterdir()}=={f.name for f in (HOME/'paper/tables').iterdir()}
    for f in tab.iterdir():assert f.read_bytes()==(HOME/'paper/tables'/f.name).read_bytes(),f.name
    print('PASS regenerated',len(list(tab.iterdir())),'table and plotting inputs',flush=True)
    py('whole/code/reader.py',tab,dest/'rounds.html')
    if (HOME/'rounds.html').exists():
        assert digest(dest/'rounds.html')==digest(HOME/'rounds.html')
    figures=py(figs/'main.py','base/cert',figs)+py(figs/'whole.py',tab,figs)
    (dest/'plots.log').write_text(figures)
    assert figures.count(': clean')==10 and 'FIGURE AUDIT' not in figures
    plist=list(figs.glob('*.pdf'))
    assert len(plist)==10
    same=sum(digest(f)==digest(HOME/'paper/figs'/f.name)for f in plist)
    print('PASS ten figure audits. Byte-identical files',same,flush=True)
    build=execute(['tectonic','--untrusted','--only-cached','--keep-logs','paper.tex'],cwd=pap)
    (dest/'build.log').write_text(build)
    assert not any(x in build.lower()for x in ['overfull','undefined','error:','warning:'])
    pdf=dest/'daf2-lifespan-movement.pdf'
    shutil.copyfile(pap/'paper.pdf',pdf)
    print('PDF SHA-256',digest(pdf))
    if (HOME/'paper/preprint.sha256').exists():
        expected=(HOME/'paper/preprint.sha256').read_text().split()[0]
        eq=expected==digest(pdf)
        print('Byte-identical manuscript',eq)
        if args.exact:assert eq and same==10
    elif (HOME/pdf.name).exists():
        eq=digest(HOME/pdf.name)==digest(pdf)
        print('Byte-identical manuscript',eq)
        if args.exact:assert eq and same==10
    elif args.exact:raise FileNotFoundError('No reference PDF')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--exact',action='store_true',help='Require identical figures and PDF on pinned setup')
    main(p.parse_args())
