"""Falsified statements must not compile after mutation."""
import sys,os,subprocess as sp,tempfile
from pathlib import Path

def check(root):
    tools=root/'bin'
    ss=Path(__file__).resolve().parent.parent/'formal'
    for name,old,new in [('Blend','312985*p - 288978*q','312984*p - 288978*q'),
                         ('Blend','-1022*q + 862*p','-1020*q + 862*p'),
                         ('Prices','bit (ge x a) + bit (ge x b) - 1','bit (ge x a) + bit (ge x b)'),
                         ('Prices','-144489 ≤ 377*r','-144488 ≤ 377*r'),
                         ('Seven','-3 ≤ cSum + 2*sSum := by','-2 ≤ cSum + 2*sSum := by'),
                         ('Seven','-10*n + 11*m ≤ num','-9*n + 11*m ≤ num')]:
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
                'omega' in log or 'type mismatch'in log.lower() or 'failed to synthesize' in log),log[:450]
            print('Rejected',name,old,'to',new)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]).resolve())
