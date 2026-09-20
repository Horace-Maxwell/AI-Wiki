"""Bind actual group checks and reversible figure insertion before publication."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['pending','group','figure-test','output']:p.add_argument('--'+k,required=True)
 a=p.parse_args();P=R/a.pending;g=a.group;out=R/a.output;assert not out.exists();files={Path(__file__)}
 dr=P/f'draft-validation-{g}-integrated.json';r=json.loads(dr.read_text());assert r['status']=='passed' and r['skipped']==0;files.add(dr)
 for name,h in r['files'].items():assert sha(R/name)==h;files.add(R/name)
 fr=P/f'checkpoint-{g}-figures.json';f=json.loads(fr.read_text());assert f['status']=='passed';files.add(fr)
 for name,h in f['files'].items():assert sha(R/name)==h;files.add(R/name)
 insertion=P/f'figure-insertion-{g}.json';ins=json.loads(insertion.read_text());prior=json.loads((P/f'checkpoint-{g}-drafts.json').read_text());files.update([insertion,P/f'figure-insertion-{g}.patch'])
 for name,rec in ins['files'].items():
  path=R/name;assert sha(path)==rec['after'];text=path.read_text();assert text.count(rec['block'])==1
  assert hashlib.sha256(text.replace(rec['block'],'',1).encode()).hexdigest()==rec['before']==prior['files'][name]
 for kind in ['schema','prose']:
  path=P/f'{kind}-{g}-integrated.json';x=json.loads(path.read_text());assert x['status']=='passed' and len(x['results'])==r['articles'];files.add(path)
  for row in x['results']:assert sha(R/row.get('file',row.get('path')))==row['sha256']
 for kind,marker,n in [('mdx','MDX and KaTeX compiled:',r['articles']),('literal',f"Literal-prose MDX: {r['articles']} files; no implicit executable expressions.",1)]:
  path=P/f'{kind}-{g}-integrated.txt';assert path.read_text().count(marker)==n;files.add(path)
 log=P/f'figure-tests-{g}-integrated.txt';assert not log.exists();run=subprocess.run([sys.executable,a.figure_test],capture_output=True,text=True,cwd=R);log.write_text(run.stdout+run.stderr)
 assert run.returncode==0 and f"Ran {f['numericTests']} tests" in log.read_text();files.update([log,R/a.figure_test])
 result=dict(status='passed',topics=len(r['topics']),articles=r['articles'],draftTests=r['tests'],numericTests=f['numericTests'],totalTests=r['tests']+f['numericTests'],browserCases=f['responsiveCases'],scope='Integrated written drafts and isolated figures; formal candidate and final page acceptance pending.',files={str(x.relative_to(R)):sha(x) for x in sorted(files)})
 with out.open('x') as h:json.dump(result,h,ensure_ascii=False,indent=2);h.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','totalTests']}))
if __name__=='__main__':main()
