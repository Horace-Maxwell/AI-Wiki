"""Bind a checked draft group and scoped research evidence without publishing."""
from pathlib import Path
import argparse,hashlib,json
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def durable(path):
 return path.is_file() and '__pycache__' not in path.parts and path.suffix not in {'.pyc','.pyo'}
def durable_tree(path):
 return (f for f in path.rglob('*') if durable(f))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ['group','output']:p.add_argument('--'+key,required=True)
 p.add_argument('--pending',required=True,type=Path);a=p.parse_args();P=a.pending;g=a.group;out=Path(a.output);assert not out.exists()
 report=P/f'draft-validation-{g}-reviewed.json';data=json.loads(report.read_text());assert data['status']=='passed' and data['skipped']==0
 files={Path(__file__),report};articles=data['articles'];topics=len(data['topics'])
 for name,digest in data['files'].items():assert sha(R/name)==digest,('Stale input',name);files.add(R/name)
 for kind in ['schema','prose']:
  path=P/f'{kind}-{g}-reviewed.json';r=json.loads(path.read_text());assert r['status']=='passed' and len(r['results'])==articles;files.add(path)
  for row in r['results']:
   assert sha(R/row.get('file',row.get('path')))==row['sha256'];assert row.get('passed',True) and not row.get('findings',[])
 for name,marker,count in [(f'mdx-{g}-reviewed.txt','MDX and KaTeX compiled:',articles),(f'literal-{g}-reviewed.txt',f'Literal-prose MDX: {articles} files; no implicit executable expressions.',1),(f'aliases-{g}-initial.txt',f'Alias metadata: {topics} files passed.',1)]:
  path=P/name;assert path.read_text().count(marker)==count;files.add(path)
 for prefix in ['drafts-','preflight-','preflight-revisions-','draft-revisions-','research-inputs-']:
  files.update(durable_tree(P/(prefix+g)))
 for path in P.glob('*'+g+'*'):
  if durable(path) and path!=out:files.add(path)
 for name in ['assemble-article-drafts.py','check-draft-group.py','extract-research-math.py','cache-research-pdfs.py','cache-research-pages.py','cache-github-reading.py','cache-github-files.py','check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs']:files.add(R/'scripts'/name)
 files.update([R/'src/content.config.ts',R/'docs/coverage.json'])
 for topic in data['topics']:
  assert not (P/topic).exists()
  for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
 result=dict(status='passed',scope='Complete written bilingual drafts and actual checks; no figures, formal candidate, freeze or publication.',reviewer='Single AI author; not independent human review',topics=topics,articles=articles,tests=data['tests'],pairedEquations=data['pairedEquations'],exercisePairs=data['exercisePairs'],uniqueSources=data['uniqueSources'],productionCounts=json.loads((R/'docs/coverage.json').read_text())['actual'],files={str(f.resolve().relative_to(R)):sha(f) for f in sorted(files)})
 with out.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','tests','pairedEquations']}))
if __name__=='__main__':main()
