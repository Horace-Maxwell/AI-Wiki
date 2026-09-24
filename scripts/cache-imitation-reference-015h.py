"""Cache fixed reference files for reading only; never execute upstream code."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,urllib.request
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015/research-inputs-015h'
C=Path('/private/tmp/aiwiki-imitation-015h');C.mkdir(exist_ok=True)
commit=json.loads((P/'imitation-commit.json').read_text())['sha']
paths=['README.md','LICENSE','src/imitation/algorithms/bc.py','src/imitation/algorithms/dagger.py','src/imitation/algorithms/mce_irl.py']
def fetch(path):
 url=f'https://raw.githubusercontent.com/HumanCompatibleAI/imitation/{commit}/{path}'
 dest=C/path.replace('/','__');assert not dest.exists(),dest
 with urllib.request.urlopen(url,timeout=40) as response:data=response.read(2_000_001)
 assert len(data)<2_000_000
 with dest.open('xb') as f:f.write(data)
 return dict(path=path,url=url,cache=str(dest),sha256=hashlib.sha256(data).hexdigest(),lines=len(data.splitlines()),scope='Cached only; no reading or execution implied.')
if __name__=='__main__':
 report=P/'code-cache.json';assert not report.exists()
 with ThreadPoolExecutor(max_workers=5) as pool:rows=list(pool.map(fetch,paths))
 with report.open('x') as f:json.dump(dict(commit=commit,files=rows),f,indent=2);f.write('\n')
 print(json.dumps([dict(path=r['path'],lines=r['lines']) for r in rows]))
