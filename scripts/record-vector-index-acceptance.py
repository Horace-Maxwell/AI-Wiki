"""Bind exact final 014a publication, passing logs and12 actually viewed article captures."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014a'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-014a.json';assert not output.exists();settings=json.loads((P/'settings-014a.json').read_text())
 checks=[('types','npm run check','Result (169 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 654'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 5305 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1308 pages'),('links','.venv/bin/python scripts/check-links.py','5528 display equations verified across 1378 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/vector-index.spec.ts','4 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-014a.json').read_text());assert stage['status']=='passed' and stage['formalTests']==61
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-014a-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-014a.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1490
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-014a-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists();assert not dest.exists() or sha(dest)==sha(src)
   if not dest.exists():shutil.copyfile(src,dest)
   screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-014a.json',P/'preservation-014a-publication.json',P/'quality-review-014a.json',P/'preview-014a.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/vector-index.spec.ts',R/'docs/research/014-vector-index-publication.md',P/'viewed-source-pages-014a.json',P/'source-evidence-014a-drafts.md',P/'source-evidence-014a-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=4,articles=8,pairedEquations=23,exercisePairs=16,newSources=5,reusedSources=1,svgFiles=16,formalCandidateTests=61,algorithmRegressionTests=5305,vitestTests=60,typeCheckedFiles=169,indexedArticles=1308,htmlPages=1378,displayEquations=5528,bilingualE2EFlows=4,viewedPageScreenshots=screenshots,commands=commands,browser='Installed Chrome with Playwright; browser plugin unavailable; exclusive static4325',scope='Exact frozen candidates and final publication. Twelve final article captures and8 isolated figures directly viewed;24 responsive cases passed. Preserved and corrected prerequisite IDs, figure title/spacing, a formal test module binding and a body search term before final acceptance. ADC validation no longer reconstructs the database; its regression check is active. Independent loops, exhaustive small graphs, hand lookup distances, Lloyd monotonicity and Euclidean error bounds verified. Authored token vectors and synthetic index data are not semantic benchmarks. No post-freeze body change, paper-model or public benchmark reproduction, independent human review or whole-edition completion. Clipboard callback stub; unchanged bookmark/progress not rerun. Remote CI separately checked.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
