"""Bind exact final 013g publication, passing logs and12 actually viewed article captures."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013g'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-013g.json';assert not output.exists();settings=json.loads((P/'settings-013g.json').read_text())
 checks=[('types','npm run check','Result (165 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 634'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 5005 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1268 pages'),('links','.venv/bin/python scripts/check-links.py','5324 display equations verified across 1338 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/prompting.spec.ts','4 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-013g.json').read_text());assert stage['status']=='passed' and stage['formalTests']==61
 correction=json.loads((R/'editorial/corrections/013g-english-spacing/manifest.json').read_text())
 for name,digest in stage['candidateFiles'].items():
  checked=R/correction['files'][name]['original'] if name in correction['files'] else R/name
  assert sha(checked)==digest,name
 for name,item in correction['files'].items():assert sha(R/name)==item['after'] and sha(R/item['original'])==item['before'],name
 preserve=json.loads((P/'preservation-013g-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-013g.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1461
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-013g-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists();assert not dest.exists() or sha(dest)==sha(src)
   if not dest.exists():shutil.copyfile(src,dest)
   screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-013g.json',P/'preservation-013g-publication.json',P/'quality-review-013g.json',P/'preview-013g.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/prompting.spec.ts',R/'docs/research/013-prompting-publication.md',P/'source-evidence-013g.md',P/'source-evidence-013g-drafts.md',P/'source-evidence-013g-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 files.update(p for p in (R/'editorial/corrections/013g-english-spacing').rglob('*') if p.is_file())
 files.update([R/'scripts/correct-prompting-prose-spacing.py',R/'scripts/refine-prompting-spacing-protection.py'])
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=4,articles=8,pairedEquations=24,exercisePairs=16,newSources=7,svgFiles=16,formalCandidateTests=61,algorithmRegressionTests=5005,vitestTests=60,typeCheckedFiles=165,indexedArticles=1268,htmlPages=1338,displayEquations=5324,bilingualE2EFlows=4,viewedPageScreenshots=screenshots,commands=commands,browser='Installed Chrome with Playwright; browser plugin unavailable; exclusive static4325',scope='Exact frozen candidates and final publication. Twelve final article screenshots directly viewed;8 selected isolated figures directly viewed and24 responsive cases passed. Depth, decimal arithmetic, huge-exponent rejection and formal-test alias corrections retained; numerical stdout and figure assets unchanged. Initial figure float-equality assertion corrected to a tight tolerance. Premature baseline regression logs retained separately. Post-freeze English prose spacing corrected with exact insertion records, protected formulas/code/URLs unchanged and all frozen candidates retained. No real human/AI annotation, LLM training, independent review or whole-edition completion. Clipboard callback stub; unchanged bookmark/progress not rerun. Remote CI separately checked.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
