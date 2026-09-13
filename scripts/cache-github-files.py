"""Cache explicitly named public GitHub UTF-8 files at full commit SHA; never execute.

Input rows: id, repository, commit, path. Fresh reports and immutable cached bytes
preserve evidence. Retrieval does not establish reading or reuse permission.
"""
import argparse,base64,hashlib,json,re,subprocess
from pathlib import Path,PurePosixPath
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from urllib.parse import quote

def api(path):return json.loads(subprocess.check_output(['gh','api',path],text=True,timeout=45))
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--cache',type=Path,required=True);p.add_argument('--report',type=Path,required=True);a=p.parse_args();assert not a.report.exists()
 rows=json.loads(a.manifest.read_text());assert len({r['id'] for r in rows})==len(rows)
 for r in rows:
  assert re.fullmatch(r'[a-z0-9-]+',r['id']) and re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',r['repository']) and re.fullmatch(r'[0-9a-f]{40}',r['commit'])
  path=PurePosixPath(r['path']);assert not path.is_absolute() and '..' not in path.parts and str(path)==r['path']
 for repo in {r['repository'] for r in rows}:assert not api('repos/'+repo)['private'],'Public sources only'
 a.cache.mkdir(parents=True,exist_ok=True)
 def fetch(row):
  r=dict(row);path=a.cache/(r['id']+'.txt');identity=a.cache/(r['id']+'.identity.json')
  try:
   if path.exists():assert json.loads(identity.read_text())==row,'Cache identity mismatch'
   else:
    obj=api('repos/'+r['repository']+'/contents/'+quote(r['path'],safe='/')+'?ref='+r['commit']);assert obj['type']=='file' and obj['encoding']=='base64' and obj['size']<=2_000_000
    data=base64.b64decode(obj['content']);data.decode('utf-8');assert len(data)==obj['size']
    with path.open('xb') as out:out.write(data)
    with identity.open('x') as out:json.dump(row,out,sort_keys=True);out.write('\n')
   r.update(status='cached',localPath=str(path.resolve()),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,url='https://github.com/'+r['repository']+'/blob/'+r['commit']+'/'+quote(r['path'],safe='/'))
  except Exception as e:r.update(status='failed',error=str(e))
  return r
 with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(fetch,rows))
 with a.report.open('x') as out:json.dump(dict(retrievedAtUTC=datetime.now(timezone.utc).isoformat(),scope='Explicit public UTF-8 file retrieval at fixed commits; no upstream code execution or reading claim.',files=results),out,indent=2);out.write('\n')
 print(json.dumps([dict(id=r['id'],status=r['status'],error=r.get('error')) for r in results]))
 if any(r['status']!='cached' for r in results):raise SystemExit(1)
if __name__=='__main__':main()
