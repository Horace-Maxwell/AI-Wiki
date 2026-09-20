"""Bind final 012d publication, declared correction and actual local validation."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';E=P/'publication-evidence-012d'
TOPICS=('ddpm','ddim','score-matching','score-sde')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-012d.json';assert not output.exists()
 checks=[('types-final','npm run check','Result (146 files)'),('content-final','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 565'),('algorithms','unittest discover test_*ml_articles.py','Ran 3930 tests'),('classical-supplement','four classical unittest modules','Ran 37 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build-final','npm run build','Indexed 1130 pages'),('links-final','.venv/bin/python scripts/check-links.py','4422 display equations verified across 1200 HTML pages'),('e2e-final','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/diffusion.spec.ts tests/e2e/math-style.spec.ts','6 passed')]
 commands=[]
 for name,command,marker in checks:
  path=E/(name+'.txt');assert marker in path.read_text(),name
  commands.append(dict(command=command,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
 assert 'pass 2' in (E/'types-final.txt').read_text()
 stage=json.loads((P/'stage-validation-012d.json').read_text());assert stage['status']=='passed' and stage['formalTests']==91
 cpath=R/'editorial/corrections/012d-ddpm-prerequisite-registration';correction=json.loads((cpath/'manifest.json').read_text())
 for name,digest in stage['candidateFiles'].items():
  if name==correction['path']:assert digest==correction['before'] and sha(R/name)==correction['after']
  else:assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-012d-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-012d.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1352
 screenshots=[]
 for topic in TOPICS:
  for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
   name=f'aiwiki-012d-{topic}-{suffix}.png';src=Path('/tmp')/name;dest=E/name
   assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-012d.json',P/'preservation-012d-publication.json',P/'quality-review-012d.json',P/'preview-012d.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/diffusion.spec.ts',R/'docs/research/012-diffusion-publication.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir());files.update(cpath.iterdir());files.update((R/'editorial/corrections/012d-numeric-prose-wrap').iterdir());files.add(R/'src/styles/global.css');files.add(R/'tests/e2e/math-style.spec.ts')
 files.update(P/f'source-evidence-012d{suffix}.md' for suffix in ('','-drafts','-figures','-integrated'))
 for topic in TOPICS:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=4,articles=8,pairedEquations=39,exercisePairs=16,newSources=10,svgFiles=16,formalCandidateTests=91,algorithmRegressionTests=3930,classicalSupplementTests=37,vitestTests=60,typeCheckedFiles=146,indexedArticles=1130,htmlPages=1200,displayEquations=4422,bilingualE2EFlows=4,mathStyleRegressionTests=2,viewedPageScreenshots=screenshots,commands=commands,browser='Browser plugin not available; installed Chrome with Playwright, exclusive static4325',scope='Exact final local publication. Candidate relationship registration corrected by declared duplicate-key removal, all article/frozen bytes unchanged. Failed type and initial DDIM overflow runs retained. Paragraph wrapping corrected; two shared math-style regressions also run. Clipboard callback stub; bookmark/progress flows not rerun. Not independent expert review, image reproduction, full-edition completion or remote CI success.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
