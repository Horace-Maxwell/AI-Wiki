"""Bind final 013c publication, actual logs and visually inspected screenshots."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013c'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-013c.json';assert not output.exists();settings=json.loads((P/'settings-013c.json').read_text())
 checks=[('types','npm run check','Result (159 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 613'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 4690 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1226 pages'),('links','.venv/bin/python scripts/check-links.py','5038 display equations verified across 1296 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/decoding.spec.ts','4 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-013c.json').read_text());assert stage['status']=='passed' and stage['formalTests']==61
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-013c-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-013c.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1435
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-013c-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-013c.json',P/'preservation-013c-publication.json',P/'quality-review-013c.json',P/'preview-013c.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/decoding.spec.ts',R/'docs/research/013-decoding-publication.md',P/'source-evidence-013c.md',P/'source-evidence-013c-drafts.md',P/'source-evidence-013c-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=4,articles=8,pairedEquations=28,exercisePairs=16,newSources=6,svgFiles=16,formalCandidateTests=61,algorithmRegressionTests=4690,vitestTests=60,typeCheckedFiles=159,indexedArticles=1226,htmlPages=1296,displayEquations=5038,bilingualE2EFlows=4,viewedPageScreenshots=screenshots,commands=commands,browser='Browser plugin not available; installed Chrome with Playwright, exclusive static4325',scope='Exact accepted candidate equals final production. Twelve final article-page screenshots and eight selected isolated figures directly inspected;24 responsive figure cases passed. Three initial prototype failures preserved and repaired before writing. No frozen-body changes. Clipboard stub; unchanged progress/bookmark flows not rerun. No GPU or full-model benchmark, independent expert review, full-edition completion or remote CI claim.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
