"""Fresh compilation and kernel replay, Lean 4.37.1. No external dependencies."""
import os,sys,re,shutil,tempfile,subprocess as sp
from pathlib import Path
from hashlib import sha256
def run(root):
    tools=root/'bin'
    seed=Path(__file__).resolve().parent.parent/'formal'
    with tempfile.TemporaryDirectory() as t:
        target=Path(t)
        env=dict(os.environ,LEAN_NUM_THREADS='1',LEAN_SYSROOT=str(root),LEAN_PATH=t,
                 PATH=str(tools)+os.pathsep+os.environ.get('PATH',''))
        def check(*cmd):
            res=sp.run(cmd,cwd=t,env=env,text=True,capture_output=True,timeout=180)
            report=res.stdout+res.stderr
            if report.strip(): print(report.strip(),flush=True)
            if res.returncode or re.search('sorryAx|PANIC at|warning:|error:|failed to replay',report):
                raise RuntimeError('compilation or replay failed')
            return report
        modules=['Blend','Prices','Seven','Link']
        imports={'Blend':['Std'],'Prices':['Std'],'Seven':['Std'],'Link':['Seven'],'Contracts':['Blend','Prices','Seven','Link']}
        declared=set()
        assert 'version 4.37.1,' in check(tools/'lean','--version')
        for name in modules+['Contracts']:
            f=seed/(name+'.lean')
            shutil.copyfile(f,target/f.name)
            s=f.read_text()
            assert not re.search(r'\b(?:unsafe|partial|native_decide|sorry|admit|axiom|run_tac|extern)\b',s)
            assert re.findall(r'^import (\w+)$',s,re.M)==imports[name]
            if name in modules:
                assert re.findall(r'^namespace (\w+)$',s,re.M)==[name]
                declared.update(name+'.'+t for t in re.findall(r'^theorem (\w+)',s,re.M))
            print(f.name,sha256(f.read_bytes()).hexdigest())
            log=check(tools/'lean','-o',name+'.olean',f.name)
        expected=set(re.findall(r'^#print axioms (\w+\.\w+)$',s,re.M))
        found={}
        for nm,ax in re.findall(r"'(\w+\.\w+)' depends on axioms: \[([^\]]*)\]",log):
            found[nm]=set(ax.replace(' ','').split(','))
        for nm in re.findall(r"'(\w+\.\w+)' does not depend on any axioms",log):found[nm]=set()
        assert len(re.findall(r'^example\b',s,re.M))==16
        assert len(expected)==43 and set(found)==expected==declared
        assert all(names<={'Classical.choice','propext','Quot.sound'}for names in found.values())
        # --fresh replays the imported constant environment from an empty kernel.
        # Contracts imports all four modules. Use a single core replay.
        result=check(tools/'leanchecker','--fresh','--verbose','Contracts')
        assert 'replaying Contracts with --fresh' in result
        print('PASS 16 explicit contracts and 43 axiom inventories. Fresh replay through Contracts.')
if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:raise SystemExit('python3 -B lean_audit.py SDK_ROOT')
    run(Path(sys.argv[1]).resolve(strict=True))
