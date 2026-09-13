"""Cache README and license text from explicit public repositories at a cutoff.

Uses authenticated gh API only for read operations. Never runs upstream code.
The output proves retrieval, not reading or reuse permission. Keep reports fresh.
"""
import argparse,base64,hashlib,json,re,subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import quote

def api(path):
    return json.loads(subprocess.check_output(['gh','api',path],text=True,timeout=45))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path);parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True);parser.add_argument('--cutoff',required=True)
    args=parser.parse_args();assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',args.cutoff)
    assert not args.report.exists(),'Keep previous evidence'
    repos=json.loads(args.manifest.read_text())
    assert repos and len(set(repos))==len(repos) and all(re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',r) for r in repos)
    def fetch(repo):
        row=dict(repository=repo)
        try:
            meta=api('repos/'+repo);assert not meta['private'],'Only explicitly public source repositories'
            commits=api('repos/'+repo+'/commits?until='+args.cutoff+'T23%3A59%3A59Z&per_page=1');assert commits,'No commit at cutoff'
            commit=commits[0];sha=commit['sha'];folder=args.cache/repo.replace('/','--')/sha;folder.mkdir(parents=True,exist_ok=True)
            entries=api('repos/'+repo+'/contents?ref='+sha)
            names=[x['name'] for x in entries if x['type']=='file' and (x['name'].lower().startswith('readme') or re.match(r'(?i)^(license|licence|copying)(\.|$)',x['name']))]
            assert any(n.lower().startswith('readme') for n in names),'No README at repository root'
            files=[]
            for name in names:
                f=folder/name
                if not f.exists():
                    obj=api('repos/'+repo+'/contents/'+quote(name,safe='')+'?ref='+sha)
                    assert obj['encoding']=='base64' and obj['size']<=2_000_000,'Unsupported or excessive text resource'
                    data=base64.b64decode(obj['content']);data.decode('utf-8')
                    with f.open('xb') as out:out.write(data)
                data=f.read_bytes();files.append(dict(name=name,path=str(f),sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),url=f'https://github.com/{repo}/blob/{sha}/{quote(name)}'))
            row.update(status='cached',commit=sha,committedAt=commit['commit']['committer']['date'],defaultBranch=meta['default_branch'],archived=meta['archived'],files=files)
        except Exception as e:row.update(status='failed',error=str(e))
        return row
    with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(fetch,repos))
    report=dict(retrievedAtUTC=datetime.now(timezone.utc).isoformat(),cutoff=args.cutoff,scope='Public README/license retrieval only; no upstream code execution, reading or permission claim.',repositories=rows)
    with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print(json.dumps([dict(repository=r['repository'],status=r['status'],commit=r.get('commit'),files=[f['name'] for f in r.get('files',[])],error=r.get('error')) for r in rows]))
    if any(r['status']!='cached' for r in rows):raise SystemExit(1)

if __name__=='__main__':main()
