"""Record scoped 014i research, revised original programs and 50 real tests."""
from pathlib import Path
import ast,hashlib,json,platform,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';A=P/'preflight-014i'
BASE='fe1161fca578789957e3cf34e801832cb34e4bef'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):
 with p.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def main():
 target=P/'checkpoint-014i-preflight.json';assert not target.exists()
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==BASE
 settings=json.loads((P/'settings-014i.json').read_text());assert len(settings)==5
 old={s['id']:s for s in json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True))}
 sources={};commands=[];template=P/'program-templates-014i'
 for topic,row in settings.items():
  for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
  assert len(row['objectives'])==2 and len(row['sources'])>=2
  for source in row['sources']:
   if source['id'] in sources:assert sources[source['id']]==source
   sources[source['id']]=source
   if source['id'] in old:assert source==old[source['id']] and row['sourceLocators'][source['id']]
  n=row['module'];path=A/(n+'.py');ast.parse(path.read_text())
  expected=(template/'common.py').read_text()+(template/(n+'.py')).read_text()+"\n\nif __name__ == '__main__':\n    import json\n    print(json.dumps(demo(), indent=2, allow_nan=False))\n"
  assert path.read_text()==expected
  r=subprocess.run([str(R/'.venv/bin/python'),str(path)],cwd=R,capture_output=True,text=True);assert r.returncode==0,r.stderr
  snapshot=A/(n+('.reviewed.stdout.txt' if n=='contextual' else '.stdout.txt'))
  assert json.loads(r.stdout)==json.loads(snapshot.read_text())
  # Canonical current snapshot for the shared draft validator; old textual outputs retained.
  current=A/(n+'.stdout.json');write(current,json.loads(r.stdout))
  commands.append(dict(program=str(path.relative_to(R)),exitCode=r.returncode,output=str(current.relative_to(R)),matchedExistingRun=str(snapshot.relative_to(R))))
 assert len(sources)==5 and set(sources)&set(old)=={'rl-draft-2015'}
 log=A/'tests-reviewed.txt';assert 'Ran 50 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
 initial=A/'tests-initial.txt';assert 'FAILED (failures=1)' in initial.read_text()
 earlier=json.loads((A/'contextual.stdout.txt').read_text());new=json.loads((A/'contextual.stdout.json').read_text())
 assert earlier['best_context_free_value']==.55 and new['best_context_free_value']==.6
 earlier['best_context_free_value']=.6;assert earlier==new
 current=json.loads((R/'docs/coverage.json').read_text())['actual'];assert current['bilingualTopics']==692 and current['articles']==1384
 book=Path('/private/tmp/aiwiki-rl-foundations-014g/sutton-barto-working-draft.pdf')
 write(P/'research-inputs-014i/reused-book.json',dict(path=str(book),sha256=sha(book),sourceId='rl-draft-2015',scope='Same cached2014–2015 PDF; new actual read range in source-evidence-014i.md and each topic sourceLocators.'))
 files={Path(__file__),R/'scripts/build-bandit-prototypes.py',R/'scripts/configure-bandit-drafts.py',R/'scripts/cache-research-pdfs.py',P/'settings-014i.json',P/'source-evidence-014i.md',P/'viewed-source-pages-014i.json',R/'src/data/catalogue.txt',R/'src/data/sources.ts',R/'requirements-examples.txt'}
 for folder in ['preflight-014i','program-templates-014i','prototype-revisions-014i','research-inputs-014i']:
  files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
 write(target,dict(status='preflight-passed',date='2026-09-23',baseline=BASE,python=platform.python_version(),numpy=np.__version__,topicsPlanned=5,originalPrograms=5,prototypeTests=50,plannedFormulaPairs=32,newSourceCandidates=4,exactSourceReuses=['rl-draft-2015'],newPublishedTopics=0,newPublishedArticles=0,commands=commands,scope='Scoped source reading, five original runnable prototypes and independent numerical/boundary checks. No bilingual manuscripts, MDX, figures, freeze or publication. One failing initial test and one separate hand-calculation correction retained; reviewed result is current.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
 print('Five programs,50 checked tests,4 new scoped sources and1 exact reuse. Production unchanged.')
if __name__=='__main__':main()
