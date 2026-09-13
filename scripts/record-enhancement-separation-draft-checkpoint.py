"""Bind actual 011k draft evidence; no freezing, production registration or pages."""
from pathlib import Path
import argparse,hashlib,json,re,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';TOPICS=['speech-enhancement','source-separation']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();assert not args.output.exists()
 files={Path(__file__),R/'scripts/compose-enhancement-separation-drafts.py',P/'source-evidence-011k-drafts.md',P/'source-evidence-011k.md',P/'checkpoint-011k-prototypes.json',P/'preflight-011k/DERIVATIONS.md',R/'docs/coverage.json',R/'src/content.config.ts'}
 sources={};equations=0;reports=[]
 for topic in TOPICS:
  folder=P/'drafts-011k'/topic;report=folder/('validation.json' if topic=='speech-enhancement' else 'validation-final.json');r=json.loads(report.read_text());assert r['status']=='passed' and r['tests']==22 and not r['skipped']
  for name,digest in r['files'].items():
   f=R/name;assert sha(f)==digest,('Stale input',name);files.add(f)
  files.add(report);reports.append(dict(topic=topic,tests=r['tests'],path=str(report.relative_to(R))));equations+=r['pairedEquations']
  for source in json.loads((folder/'metadata.json').read_text())[topic]['sources']:
   if source['id'] in sources:assert sources[source['id']]==source
   sources[source['id']]=source
  for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
  assert not (P/topic).exists();files.update(folder.glob('*'))
 assert equations==17 and len(sources)==8
 for name in ['schema-011k-final.json','prose-011k-final.json']:
  f=P/name;r=json.loads(f.read_text());assert r['status']=='passed' and len(r['results'])==4;files.add(f)
  for row in r['results']:
   assert sha(R/row.get('file',row.get('path')))==row['sha256'];assert row.get('passed',True) and not row.get('findings',[])
 for name,marker,count in [('mdx-011k-final.txt','MDX and KaTeX compiled:',4),('literal-011k-final.txt','Literal-prose MDX: 4 files; no implicit executable expressions.',1),('aliases-011k.txt','Alias metadata: 2 files passed.',1)]:
  f=P/name;assert f.read_text().count(marker)==count;files.add(f)
 for n in ['source-downloads-011k.json','github-sources-011k.json','github-files-011k.json']:files.add(P/n)
 for n in ['check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs']:files.add(R/'scripts'/n)
 rev=P/'draft-revisions-011k/negative-mask';old=json.loads((rev/'validation.json').read_text())
 for lang in ['en','zh']:
  before=rev/(lang+'.mdx');after=P/f'drafts-011k/source-separation/{lang}.mdx';assert sha(before)==old['files'][str(after.relative_to(R))]
  for pattern in [r'```python\n(.*?)\n```',r'^\$\$\n(.*?)\n\$\$$']:assert re.findall(pattern,before.read_text(),re.S|re.M)==re.findall(pattern,after.read_text(),re.S|re.M)
 files.update(f for f in rev.rglob('*') if f.is_file())
 actual=json.loads((R/'docs/coverage.json').read_text())['actual'];assert actual['bilingualTopics']==538 and actual['articles']==1076
 changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines();assert set(changed)<={'docs/PROGRESS.md','editorial/pending-011/NEXT.md'},changed
 result=dict(status='passed',scope='Complete original written bilingual drafts only; no figures, candidate, freezing or article-page acceptance',reviewer='Single AI author; not independent human review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),topics=2,articles=4,pairedEquations=17,explainedExercisePairs=8,uniqueNewSources=8,tests=44,reports=reports,productionCounts=actual,files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
 with args.output.open('x') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','pairedEquations','tests']}))
if __name__=='__main__':main()
