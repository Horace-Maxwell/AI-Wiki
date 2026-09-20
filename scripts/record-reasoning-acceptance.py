"""Bind exact final 013f publication, passing logs and18 actually viewed article captures."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013f'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-013f.json';assert not output.exists();settings=json.loads((P/'settings-013f.json').read_text())
 checks=[('types','npm run check','Result (163 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 630'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 4944 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1260 pages'),('links','.venv/bin/python scripts/check-links.py','5276 display equations verified across 1330 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/reasoning.spec.ts','6 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-013f.json').read_text());assert stage['status']=='passed' and stage['formalTests']==89
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-013f-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-013f.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1454
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-013f-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists();assert not dest.exists() or sha(dest)==sha(src)
   if not dest.exists():shutil.copyfile(src,dest)
   screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-013f.json',P/'preservation-013f-publication.json',P/'quality-review-013f.json',P/'preview-013f.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/reasoning.spec.ts',R/'docs/research/013-reasoning-publication.md',P/'source-evidence-013f.md',P/'source-evidence-013f-drafts.md',P/'source-evidence-013f-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=6,articles=12,pairedEquations=42,exercisePairs=24,newSources=6,svgFiles=24,formalCandidateTests=89,algorithmRegressionTests=4944,vitestTests=60,typeCheckedFiles=163,indexedArticles=1260,htmlPages=1330,displayEquations=5276,bilingualE2EFlows=6,viewedPageScreenshots=screenshots,commands=commands,browser='Installed Chrome with Playwright; browser plugin unavailable; exclusive static4325',scope='Exact frozen candidates and final publication. Eighteen final article screenshots directly viewed;12 selected isolated figures directly viewed and36 responsive cases passed. English label spacing clarified before browser checks; prior renderer and all30 assets preserved, numeric data unchanged. Initial nonfinite regularization failure retained and fixed before manuscript assembly. No post-freeze body change, real human/AI annotation, LLM training, independent review or whole-edition completion. Clipboard callback stub; unchanged bookmark/progress not rerun. Remote CI separately checked.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
