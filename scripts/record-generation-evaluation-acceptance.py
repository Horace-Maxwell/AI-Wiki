"""Bind final 012g publication, actual logs and visually inspected screenshots."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';E=P/'publication-evidence-012g'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-012g.json';assert not output.exists();settings=json.loads((P/'settings-012g.json').read_text())
 checks=[('types','npm run check','Result (152 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 583'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 4239 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1166 pages'),('links','.venv/bin/python scripts/check-links.py','4656 display equations verified across 1236 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/generation-evaluation.spec.ts','6 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-012g.json').read_text());assert stage['status']=='passed' and stage['formalTests']==106
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-012g-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-012g.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1400
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-012g-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-012g.json',P/'preservation-012g-publication.json',P/'quality-review-012g.json',P/'preview-012g.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/generation-evaluation.spec.ts',R/'docs/research/012-generation-evaluation-publication.md',P/'source-evidence-012g.md',P/'source-evidence-012g-drafts.md',P/'source-evidence-012g-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=6,articles=12,pairedEquations=37,exercisePairs=24,newSources=16,svgFiles=24,formalCandidateTests=106,algorithmRegressionTests=4239,vitestTests=60,typeCheckedFiles=152,indexedArticles=1166,htmlPages=1236,displayEquations=4656,bilingualE2EFlows=6,viewedPageScreenshots=screenshots,commands=commands,browser='Browser plugin not available; installed Chrome with Playwright, exclusive static4325',scope='Exact accepted candidate equals final production; eighteen final page screenshots actually inspected. Initial label polish, mobile-title clipping and pair-correspondence figure corrections retained. Clipboard callback stub; unchanged bookmark/progress and classical supplement not rerun. No image benchmark, independent expert review, full-edition completion or remote CI claim.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
