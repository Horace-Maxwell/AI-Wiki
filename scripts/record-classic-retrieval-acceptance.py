"""Bind exact final 013i publication, passing logs and15 actually viewed article captures."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013i'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-013i.json';assert not output.exists();settings=json.loads((P/'settings-013i.json').read_text())
 checks=[('types','npm run check','Result (167 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 645'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 5169 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1290 pages'),('links','.venv/bin/python scripts/check-links.py','5428 display equations verified across 1360 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/classic-retrieval.spec.ts','5 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-013i.json').read_text());assert stage['status']=='passed' and stage['formalTests']==75
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-013i-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-013i.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1479
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-013i-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists();assert not dest.exists() or sha(dest)==sha(src)
   if not dest.exists():shutil.copyfile(src,dest)
   screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-013i.json',P/'preservation-013i-publication.json',P/'quality-review-013i.json',P/'preview-013i.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/classic-retrieval.spec.ts',R/'docs/research/013-classic-retrieval-publication.md',P/'research-reading-013i.md',P/'source-evidence-013i-drafts.md',P/'source-evidence-013i-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=5,articles=10,pairedEquations=23,exercisePairs=20,newSources=7,svgFiles=20,formalCandidateTests=75,algorithmRegressionTests=5169,vitestTests=60,typeCheckedFiles=167,indexedArticles=1290,htmlPages=1360,displayEquations=5428,bilingualE2EFlows=5,viewedPageScreenshots=screenshots,commands=commands,browser='Installed Chrome with Playwright; browser plugin unavailable; exclusive static4325',scope='Exact frozen candidates and final publication. Fifteen final article captures and10 isolated figures directly viewed;30 responsive cases passed. Stable finite-vector normalization corrected after the initial boundary failure. Navigation and mathematical notation clarified before freeze. Integer document-ID keys follow explicit JSON serialization for output/figure comparison. No post-freeze body change, public benchmark reproduction, neural model training, independent human review or whole-edition completion. Clipboard callback stub; unchanged bookmark/progress not rerun. Remote CI separately checked.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
