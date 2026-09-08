"""Manual research helper; requires requests and beautifulsoup4. Never used by builds."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,requests
from bs4 import BeautifulSoup
import argparse
parser=argparse.ArgumentParser()
parser.add_argument('--cache',type=Path,default=Path('/tmp/aiwiki-depth-stereo-010s'))
base=parser.parse_args().cache
base.mkdir(parents=True,exist_ok=True)
ids=['1406.2283','1806.01260','1907.01341','1703.04309','2406.09414','2511.10647','2501.09898']
def fetch(ident):
 url='https://arxiv.org/abs/'+ident
 try:
  r=requests.get(url,timeout=40);r.raise_for_status();raw=r.content;(base/f'{ident}-abs.html').write_bytes(raw);s=BeautifulSoup(raw,'html.parser');h=s.select_one('.submission-history');title=s.select_one('meta[name="citation_title"]');authors=[a['content'] for a in s.select('meta[name="citation_author"]')]
  return {'arxiv':ident,'url':url,'accessedAt':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(raw).hexdigest(),'title':title['content'] if title else None,'authors':authors,'submissionHistory':h.get_text(' ',strip=True) if h else None}
 except Exception as e:return {'arxiv':ident,'url':url,'error':str(e)}
with ThreadPoolExecutor(max_workers=4) as pool:result=list(pool.map(fetch,ids))
(base/'histories.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for r in result:print(json.dumps(r,ensure_ascii=False))
