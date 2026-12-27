"""Self-contained Russian reader. All empirical lines come from checked integer totals."""
from pathlib import Path
import json,sys

def main(table,dest):
    d=json.loads((table/'metrics.json').read_text())
    for key in ('O_full','S_full'):
        item=d[key]
        assert [sum(v)for v in zip(*item['rounds'])]==[item[k]for k in ('t','v','c')]
    data=json.dumps(d,separators=(',',':'))
    assert '<' not in data
    text=Path(__file__).with_name("reader.in").read_text()
    assert text.count('@@RESULTS@@')==1
    dest.write_text(text.replace('@@RESULTS@@',data))
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    main(*map(Path,sys.argv[1:]))
