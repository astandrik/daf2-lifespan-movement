"""Change the new curve in temporary proof copies. Check a positive baseline first."""
from pathlib import Path
import os,shutil,tempfile,sys,subprocess as sp

def run(sdk):
    folder=Path(__file__).resolve().parents[1]/'formal'
    with tempfile.TemporaryDirectory()as tmp:
        env=dict(os.environ,LEAN_PATH=tmp,LEAN_NUM_THREADS='1',LEAN_SYSROOT=str(sdk),
                 PATH=str(sdk/'bin')+os.pathsep+os.environ.get('PATH',''))
        def build(name):
            res=sp.run([sdk/'bin/lean','-o',name+'.olean',name+'.lean'],cwd=tmp,env=env,
                       timeout=150,text=True,capture_output=True)
            return res.returncode,res.stdout+res.stderr
        for mod in ['Seven','Link']:
            shutil.copyfile(folder/(mod+'.lean'),Path(tmp)/(mod+'.lean'))
            rc,log=build(mod)
            assert rc==0 and 'error:' not in log and 'warning:' not in log,log[-660:]
        f=Path(tmp)/'Link.lean'
        source=f.read_text()
        tests=[('⟨a,c,k,h,2⟩, ⟨b,a,j,j,3⟩','⟨a,c,k,h,3⟩, ⟨b,a,j,j,3⟩','decide'),
               ('24454*d < 24007*r','24453*d < 24007*r','omega'),
               ('2*d ≤ z es ∧ z es ≤ 3*d','2*d ≤ z es ∧ z es ≤ 2*d','omega')]
        for a,b,why in tests:
            assert source.count(a)==1
            f.write_text(source.replace(a,b))
            rc,log=build('Link')
            assert rc!=0 and 'Link.lean:'in log and 'error:'in log and 'PANIC' not in log,log[:750]
            assert why in log,log[:750]
            print('Rejected',a,'to',b,flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve(strict=True))
