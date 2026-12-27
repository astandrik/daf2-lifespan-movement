"""Verify supplied files only. No optimizer or network required for the default set."""
from pathlib import Path
from hashlib import sha256
import sys,subprocess,argparse,os

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path)
    ap.add_argument('--rscript',default='Rscript')
    ap.add_argument('--networks',action='store_true')
    args=ap.parse_args()
    root=Path(__file__).resolve().parents[1]
    source=root/'data/input.csv'
    result=root/'cert'
    manifest=root/'SHA256SUMS'
    if manifest.is_file():
        rows=manifest.read_text().splitlines()
        names=set()
        for r in rows:
            digest,fn=r.split('  ',1)
            assert fn not in names
            names.add(fn)
            path=root/fn
            assert path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(root)
            assert sha256(path.read_bytes()).hexdigest()==digest,fn
        print('Verified',len(names),'listed SHA-256 digests.',flush=True)
    def run(name,*args):
        subprocess.run([sys.executable,'-B',root/'code'/(name+'.py'),*args],check=True)
    run('crosscheck',result)
    run('verify_profile',source,result)
    if args.raw:
        run('check_workbook',args.raw,source)
        run('decimal_check',args.raw,source,result)
        subprocess.run([args.rscript,'--vanilla',root/'code/verify.R',source,
                        args.raw/'all_spans.csv.gz',result],check=True)
    if args.networks:
        run('network',source,result,'--check')
        from intervals import build
        from scalar import U,included,groups
        from fractions import Fraction as F
        import json
        for file in sorted((result/'intervals').glob('*.json')):
            w=json.loads(file.read_text())
            e=F(w['hours'])*U/24
            d=e.denominator
            x,y=[[(t*d,v*d) for t,v in included(arm)] for arm in groups(source,'O')]
            lp=build(x,y,e.numerator,U*d)
            assert lp.validate(**w['witness'])==F(w['B'])
        print('Six interval witnesses passed.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main()
