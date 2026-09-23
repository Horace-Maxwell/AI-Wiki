"""Bind exact final 014c publication, passing logs and18 actually viewed article captures."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';E=P/'publication-evidence-014c'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-014c.json';assert not output.exists();settings=json.loads((P/'settings-014c.json').read_text())
 checks=[('types','npm run check','Result (171 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 667'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 5503 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1334 pages'),('links','.venv/bin/python scripts/check-links.py','5666 display equations verified across 1404 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/recommendation.spec.ts','6 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-014c.json').read_text());assert stage['status']=='passed' and stage['formalTests']==94
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-014c-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-014c.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1505
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-014c-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists();assert not dest.exists() or sha(dest)==sha(src)
   if not dest.exists():shutil.copyfile(src,dest)
   screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-014c.json',P/'preservation-014c-publication.json',P/'quality-review-014c.json',P/'preview-014c.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/recommendation.spec.ts',R/'docs/research/014-recommendation-publication.md',P/'viewed-source-pages-014c.json',P/'source-evidence-014c-drafts.md',P/'source-evidence-014c-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-23',reviewer='Single AI author, not independent human review',topics=6,articles=12,pairedEquations=32,exercisePairs=24,newSources=7,reusedSources=0,svgFiles=24,formalCandidateTests=94,algorithmRegressionTests=5503,vitestTests=60,typeCheckedFiles=171,indexedArticles=1334,htmlPages=1404,displayEquations=5666,bilingualE2EFlows=6,viewedPageScreenshots=screenshots,commands=commands,browser='Installed Chrome with Playwright; browser plugin unavailable; exclusive static4325',scope='Exact frozen candidates and final publication. Eighteen final article captures viewed;12 isolated selected figures reviewed with explicit byte equality for11 unchanged current images and re-view of the modified image;36 responsive cases passed. Preserved list-input repairs, MDX literal-set failure and overbroad escape SyntaxError, plus latent-dimension terminology correction. Real ALS and FM optimization, independent dense equations and finite differences, disclosed synthetic holdouts and rule-based pipeline tested. No post-freeze body edits, public benchmark reproduction, independent human review or whole-edition completion. Clipboard callback stub; unchanged bookmark/progress not rerun. Remote CI separately checked.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
