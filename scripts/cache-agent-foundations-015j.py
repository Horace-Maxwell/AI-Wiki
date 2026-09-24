"""Cache identified primary sources for reading; never execute upstream content."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,urllib.request
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015/research-inputs-015j'
C=Path('/private/tmp/aiwiki-agent-foundations-015j')
SOURCES={
'react-v3.pdf':'https://arxiv.org/pdf/2210.03629v3',
'toolformer-v1.pdf':'https://arxiv.org/pdf/2302.04761v1',
'mrkl-v1.pdf':'https://arxiv.org/pdf/2205.00445v1',
'brooks-aim864.pdf':'https://people.csail.mit.edu/brooks/papers/AIM-864.pdf',
'json-schema-validation.html':'https://json-schema.org/draft/2020-12/json-schema-validation',
'json-schema-core.html':'https://json-schema.org/draft/2020-12/json-schema-core'}
def fetch(item):
 name,url=item;path=C/name;assert not path.exists()
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'AIWiki-source-research/1.0'})
  with urllib.request.urlopen(req,timeout=50) as response:data=response.read(15_000_001)
  assert len(data)<15_000_000
  if name.endswith('.pdf'):assert data.startswith(b'%PDF')
  with path.open('xb') as f:f.write(data)
  return dict(file=name,url=url,cache=str(path),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),status='cached-not-read')
 except Exception as e:return dict(file=name,url=url,status='failed',error=str(e))
if __name__=='__main__':
 P.mkdir(exist_ok=True);C.mkdir(exist_ok=True);dest=P/'source-cache-initial.json';assert not dest.exists()
 with ThreadPoolExecutor(max_workers=6) as pool:rows=list(pool.map(fetch,SOURCES.items()))
 with dest.open('x') as f:json.dump(dict(accessed='2026-09-24',scope='Local research cache only; neither read nor copied into publication.',sources=rows),f,indent=2);f.write('\n')
 print(json.dumps([{k:r[k] for k in ('file','status')} for r in rows]))
