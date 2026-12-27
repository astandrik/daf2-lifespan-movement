"""Negative controls on private temporary copies. No original certificate is edited."""
from pathlib import Path
import shutil,sys,json,tempfile,subprocess,os

def lean_bad(root):
    root=Path(root).resolve()
    src=Path(__file__).resolve().parents[1]/'formal'
    tests=[
        ('Envelope','min (r.val i 2) (r.val 2 j) ≤ r.val i j + d','0 ≤ r.val i j + d'),
        ('Cuts','bit a + bit b + bit j + bit h - 3','bit a + bit b + bit j + bit h - 2'),
        ('Cuts','t ≤ rt+rv ∧ rt+rv ≤ v','t ≤ rt+rv ∧ rt+rv ≤ v+1'),
        ('Cuts','2*losses ≤ 5*m','2*losses ≤ 4*m')]
    with tempfile.TemporaryDirectory() as tmp:
        env=dict(os.environ,LEAN_PATH=tmp,LEAN_SYSROOT=str(root),LEAN_NUM_THREADS='1',
                 PATH=str(root/'bin')+os.pathsep+os.environ.get('PATH',''))
        for k,(mod,frm,to) in enumerate(tests):
            f=Path(tmp)/('FalseClaim'+str(k)+'.lean')
            s=(src/(mod+'.lean')).read_text()
            assert s.count(frm)==1
            f.write_text(s.replace(frm,to))
            r=subprocess.run([root/'bin/lean',f.name],cwd=tmp,env=env,capture_output=True,text=True,timeout=60)
            log=r.stdout+r.stderr
            assert r.returncode!=0 and 'error' in log and 'omega' in log and 'PANIC' not in log,log[:500]
            print('Rejected',mod,frm,'->',to,flush=True)

def data_bad(cert,table,gz,rs):
    source=Path(__file__).with_name('verify.R').resolve()
    for target in ('plan','u'):
        with tempfile.TemporaryDirectory() as tmp:
            dst=Path(tmp)/'result'
            shutil.copytree(cert,dst)
            w=dst/'witness/O_rows.json'
            s=json.loads(w.read_text())
            if target=='plan':s['net']['plan'][0][2]+=1
            else:s['net']['u'][0]+=5
            w.write_text(json.dumps(s))
            r=subprocess.run([rs,'--vanilla',str(source),str(Path(table).resolve()),
                     str(Path(gz).resolve()),str(dst)],capture_output=True,text=True,timeout=70,cwd=tmp)
            row='sum(wgt) == den' if target=='plan' else 'outer('
            assert r.returncode!=0 and row in r.stderr,r.stderr[:450]
            print('Rejected modified',target,flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    if sys.argv[1]=='lean':lean_bad(sys.argv[2])
    elif sys.argv[1]=='data':data_bad(*sys.argv[2:])
    else:raise ValueError('lean or data')
