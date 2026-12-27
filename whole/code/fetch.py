"""Optionally fetch two open data files individually. No requests on import."""
from hashlib import sha256
from pathlib import Path
import sys
from urllib.request import Request, urlopen

PIN = {
    'all_spans.csv.gz': (
      'https://raw.githubusercontent.com/nstroustrup/2022_hierarchical_process_model/'
      'ce9208276dc2fdaad860911da74a393b44d459ad/data/all_spans.csv.gz',
      '628bc048979e90d65bbde632604e10db9f8e8955ef7638054dce0cfb04ade98f'),
    '8924689.xlsx': (
      'https://pmc-oa-opendata.s3.amazonaws.com/PMC8924689.1/mmc2.xlsx',
      '643807d9c8676edf72e9debdae5302ea4fb4c3bc33dd130fc27bdcb89987bc23')
}

def check(name, blob):
    digest=sha256(blob).hexdigest()
    if digest != PIN[name][1]:
        raise ValueError(f"check version of {name} ({digest})")
    print(name, len(blob), digest)

def fetch(dest):
    dest.mkdir(parents=True, exist_ok=True)
    for name,(url,_) in PIN.items():
        path=dest/name
        if path.is_file():
            check(name, path.read_bytes())
            continue
        req=Request(url, headers={'User-Agent':'Worm-outcome-replication/1.0'})
        with urlopen(req, timeout=45) as data:
            if data.geturl()!=url:
                raise ValueError('Unexpected redirect')
            blob=data.read(4_000_000)
        check(name,blob)
        with path.open('xb') as handle:
            handle.write(blob)

if __name__=='__main__':
    fetch(Path(sys.argv[1]))
