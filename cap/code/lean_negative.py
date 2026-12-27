"""Falsified statements must not compile after mutation."""
import sys,os,subprocess as sp,tempfile
from pathlib import Path

def check(root):
    tools=root/'bin'
    ss=Path(__file__).resolve().parent.parent/'formal'
    for name,old,new in [
        ('Selection','115 * k < 88 * r','115 * k < 89 * r'),
        ('Selection','1004 ≤ q','1003 ≤ q'),
        ('Selection','63 * k ≤ 47 * r','62 * k ≤ 47 * r'),
        ('Selection','0 < score 9233 10000 256 377','0 < score 9233 10000 384 565')]:
        s=(ss/(name+'.lean')).read_text()
        assert s.count(old)==1
        with tempfile.TemporaryDirectory()as tmp:
            p=Path(tmp)/(name+'.lean')
            p.write_text(s.replace(old,new))
            env=dict(os.environ,LEAN_PATH=tmp,LEAN_SYSROOT=str(root),LEAN_NUM_THREADS='1',
                     PATH=str(tools)+os.pathsep+os.environ.get('PATH',''))
            res=sp.run([tools/'lean',p.name],cwd=tmp,env=env,text=True,capture_output=True,timeout=60)
            log=res.stdout+res.stderr
            assert res.returncode!=0 and 'error:' in log and 'PANIC' not in log and (
                'omega' in log or 'type mismatch'in log.lower() or 'failed to synthesize' in log or 'decide' in log),log[:450]
            print('Rejected',name,old,'to',new)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]).resolve())
