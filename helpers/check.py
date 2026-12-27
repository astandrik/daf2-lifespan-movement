"""Verify the provided main witnesses without numerical packages or network."""
from pathlib import Path
import subprocess as sp
from hashlib import sha256
import argparse, sys

ROOT=Path(__file__).resolve().parents[1]

def integrity():
    names=set()
    for row in (ROOT/'SHA256SUMS').read_text().splitlines():
        want,name=row.split('  ',1)
        p=ROOT/name
        assert name not in names and p.is_file() and p.resolve().is_relative_to(ROOT)
        assert not p.is_symlink() and sha256(p.read_bytes()).hexdigest()==want,name
        names.add(name)
    assert 'prepare.py'in names and 'helpers/check.py'in names
    print('SHA-256 manifest verified',len(names),flush=True)

def checks(raw):
    def run(file,*args):
        sp.run([sys.executable,'-S','-B',ROOT/file,*args],cwd=ROOT,check=True)
    run('helpers/claims.py')
    run('helpers/fraction_curve.py')
    run('helpers/check_grid.py')
    run('helpers/latest.py')
    run('base/code/check_saved.py')
    folder=Path('whole/cert')
    data=Path('whole/data/input.csv')
    extra=['--raw',raw]if raw else []
    run('whole/code/verify.py',folder,data,*extra)
    run('whole/code/recorded_check.py',folder/'recorded',data)
    run('whole/code/censor_check.py',folder/'censored',data)
    run('whole/code/counterexample.py')
    run('whole/code/review_checks.py',folder,data)
    run('whole/code/negative.py',folder,data)
    run('cap/code/verify.py',*extra)
    run('cap/code/observed.py',*extra)
    run('cap/code/negative.py')
    if raw:
        run('base/code/decimal_check.py',raw,'base/data/input.csv','base/cert')
        run('helpers/recorded_xml.py',raw)
    print('PASS supplied assignment checks'+(' with source replay'if raw else ' on normalized lists'))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path)
    p.add_argument('--working-copy',action='store_true',help='Skip manifest during manuscript development')
    opt=p.parse_args()
    if not opt.working_copy:integrity()
    if not (ROOT/'base/data/input.csv').is_file():
        raise SystemExit('Reconstruct the input in a local copy with prepare.py first. See REPRODUCE.md.')
    checks(opt.raw.resolve() if opt.raw else None)
