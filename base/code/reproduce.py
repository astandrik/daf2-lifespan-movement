"""Build into a NEW destination, with the untouched published sources on disk.
No download, installation, git, service calls or system configuration changes.
"""
from pathlib import Path
import argparse,os,shutil,sys,subprocess,hashlib,json,time

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--xlsx-python',default=sys.executable)
    ap.add_argument('--rscript',default='Rscript')
    ap.add_argument('--compiler',default='c++')
    ap.add_argument('--lean-sdk',type=Path)
    ap.add_argument('--search-contact',action='store_true',help='Also re-search the latent switch')
    flags=ap.parse_args()
    root=Path(__file__).resolve().parent.parent
    code=root/'code'
    dest=flags.out.resolve()
    if dest.exists():raise FileExistsError(f'choose a new output directory: {dest}')
    dest.mkdir(mode=0o700,parents=True)
    raw=flags.raw.resolve(strict=True)
    data=dest/'data'
    calc=dest/'cert'
    temp=dest/'tmp'
    temp.mkdir()
    calc.mkdir()
    env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',
         VECLIB_MAXIMUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1',
         MPLBACKEND='Agg',MPLCONFIGDIR=str(temp/'mpl'),TMPDIR=str(temp),
         SOURCE_DATE_EPOCH='1798376400',LC_ALL='C')
    env.pop('PYTHONPATH',None)
    def execute(cmd,cwd=dest):
        start=time.monotonic()
        proc=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True,timeout=480)
        text=proc.stdout+proc.stderr
        if proc.returncode:
            print(text[-2550:])
            raise RuntimeError('Failed: '+str(cmd[0]))
        print(text.strip().splitlines()[-1][:175] if text.strip() else 'completed',
              f"({time.monotonic()-start:.2f}s)",flush=True)
        return text
    def run(name,*args,python=sys.executable):
        print('>>',name,flush=True)
        return execute([python,'-B',code/(name+'.py'),*args])
    def same(a,b):
        if a.read_bytes()!=b.read_bytes():
            raise ValueError('version mismatch: '+a.name)
    binpath=temp/'primal'
    source=data/'input.csv'
    run('extract',raw,data,python=flags.xlsx_python)
    run('check_workbook',raw,source)
    same(root/'data/input.csv',source)
    shutil.copyfile(data/'flow.csv',calc/'flow.csv')
    execute([flags.compiler,'-std=c++17','-O3','-Wall','-Wextra','-pedantic',code/'primal.cpp','-o',binpath])
    for task in ('replay','aggregation','compensation','path','stress'):run(task,source,binpath,calc)
    run('network',source,calc)
    run('network',source,root/'cert','--check')
    run('blocks',source,binpath,calc)
    run('validation',binpath,calc/'validation.json')
    run('extra_tests',binpath,calc/'additional.json')
    run('precision',raw,source,binpath,calc/'precision.json')
    run('decimal_check',raw,source,root/'cert')
    run('profile_test',calc/'checked-profiles.json')
    run('chronology',source,calc/'chronology')
    run('verify_profile',source,calc)
    run('verify_profile',source,root/'cert')
    run('intervals',source,calc/'intervals','0','6','12')
    if flags.search_contact:
        run('boundary',source,calc/'intervals')
    else:
        for name in ('left','at','right'):
            fp=Path('intervals')/(name+'.json')
            shutil.copyfile(root/'cert'/fp,calc/fp)
    run('interval_check',source,calc/'intervals',binpath)
    run('interval_check',source,root/'cert/intervals',binpath)
    run('crosscheck',calc)
    run('crosscheck',root/'cert')
    for folder in (root/'cert',calc):
        print('>> R check',folder.parent.name,flush=True)
        report=execute([flags.rscript,'--vanilla',code/'verify.R',source,raw/'all_spans.csv.gz',folder])
        assert 'Verified 114 primal-dual pairs' in report
    run('reject','data',calc,source,raw/'all_spans.csv.gz',flags.rscript)
    if flags.lean_sdk:
        sdk=flags.lean_sdk.resolve(strict=True)
        run('lean_audit',sdk)
        run('reject','lean',sdk)
    names={str(p.relative_to(calc)) for p in calc.rglob('*') if p.is_file()}
    assert names=={str(p.relative_to(root/'cert')) for p in (root/'cert').rglob('*')if p.is_file()}
    # Some equivalent optimizer choices can yield different primal plans.
    # Compare all value tables and the certified outputs separately.
    for f in calc.glob('*.csv'):same(f,root/'cert'/f.name)
    for f in ['validation.json','additional.json','precision.json','checked-profiles.json']:
        same(calc/f,root/'cert'/f)
    for f in (calc/'intervals').glob('*.json'):
        r=json.loads(f.read_text())
        s=json.loads((root/'cert/intervals'/f.name).read_text())
        assert r['hours']==s['hours'] and r['B']==s['B']
    for f in ['switch.json']:
        x,y=[json.loads((p/f).read_text())for p in (calc,root/'cert')]
        assert x['S']['linked']['root']==y['S']['linked']['root']
        assert x['S']['free_root']==y['S']['free_root']
    count=sum((root/'cert'/p).read_bytes()==(calc/p).read_bytes() for p in names)
    print('PASS: same objective tables and checks;',count,'out of',len(names),'result files byte-identical',
        'including a new search' if flags.search_contact else 'including three supplied contact records')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main()
