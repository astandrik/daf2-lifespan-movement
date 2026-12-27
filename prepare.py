"""Restore the two omitted input tables in a new, local analysis copy.
This command only reads files from disk. Download the open sources separately.
"""
from pathlib import Path
from hashlib import sha256
import sys, os, subprocess, shutil, argparse

HERE=Path(__file__).resolve().parent
DIGEST='92b88ec31ef48f6a82a7f369be9b9ebb5418d163a1cc7b2067f2a77bf08a2e18'

def main(args):
    raw=args.raw.resolve(strict=True)
    dest=args.directory.resolve()
    if dest==HERE or dest.is_relative_to(HERE) or dest.exists():
        raise ValueError('Use a fresh path outside the release directory')
    items=[(a.split('  ',1)) for a in (HERE/'SHA256SUMS').read_text().splitlines()]
    names=set()
    for h,key in items:
        p=HERE/key
        assert key not in names and p.is_file() and not p.is_symlink()
        assert not Path(key).is_absolute() and '..' not in Path(key).parts
        assert p.resolve().is_relative_to(HERE) and sha256(p.read_bytes()).hexdigest()==h,key
        names.add(key)
    assert {'prepare.py','base/code/extract.py','helpers/check.py','whole/code/verify.py'}<=names
    assert not {'base/data/input.csv','whole/data/input.csv'}&names
    dest.mkdir(mode=0o700,parents=True)
    for key in sorted(names|{'SHA256SUMS'}):
        p=dest/key
        p.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(HERE/key,p)
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1')
    env.pop('PYTHONPATH',None)
    temp=dest/'local-extract'
    subprocess.run([args.xlsx_python,'-B',dest/'base/code/extract.py',raw,temp],
                   env=env,check=True,timeout=120)
    table=temp/'input.csv'
    assert sha256(table.read_bytes()).hexdigest()==DIGEST
    assert (temp/'flow.csv').read_bytes()==(dest/'base/cert/flow.csv').read_bytes()
    for part in ('base','whole'):
        to=dest/part/'data/input.csv'
        to.parent.mkdir(exist_ok=True)
        shutil.copyfile(table,to)
        assert sha256(to.read_bytes()).hexdigest()==DIGEST
    print('PASS input tables reconstructed from the pinned archives',DIGEST)
    print('Next, run python3 -B helpers/check.py inside the new analysis copy.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('raw',type=Path,help='Directory with 8924689.xlsx and all_spans.csv.gz')
    p.add_argument('directory',type=Path,help='New, local analysis directory outside this release')
    p.add_argument('--xlsx-python',default=sys.executable,help='Interpreter with openpyxl')
    main(p.parse_args())
