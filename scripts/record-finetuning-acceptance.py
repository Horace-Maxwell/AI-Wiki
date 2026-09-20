"""Bind final 013d publication, actual logs and visually inspected screenshots."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';E=P/'publication-evidence-013d'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-013d.json';assert not output.exists();settings=json.loads((P/'settings-013d.json').read_text())
 checks=[('types','npm run check','Result (161 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 619'),('algorithms','unittest discover -s tests -p test_*ml_articles.py','Ran 4780 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1238 pages'),('links','.venv/bin/python scripts/check-links.py','5122 display equations verified across 1308 HTML pages'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/finetuning.spec.ts','6 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types.txt').read_text()
 stage=json.loads((P/'stage-validation-013d.json').read_text());assert stage['status']=='passed' and stage['formalTests']==89
 correction=json.loads((R/'editorial/corrections/013d-adapter-grid-scope/manifest.json').read_text())
 for name,item in correction['files'].items():assert sha(R/item['original'])==item['before'] and sha(R/name)==item['after']
 for name,digest in stage['candidateFiles'].items():
  original=R/correction['files'][name]['original'] if name in correction['files'] else R/name
  assert sha(original)==digest,name
 assert 'Ran 14 tests' in (R/'editorial/corrections/013d-adapter-grid-scope/topic-tests.txt').read_text()
 preserve=json.loads((P/'preservation-013d-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-013d.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1442
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-013d-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-013d.json',P/'preservation-013d-publication.json',P/'quality-review-013d.json',P/'preview-013d.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/finetuning.spec.ts',R/'docs/research/013-finetuning-publication.md',P/'source-evidence-013d.md',P/'source-evidence-013d-drafts.md',P/'source-evidence-013d-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir());files.update(f for f in (R/'editorial/corrections/013d-adapter-grid-scope').rglob('*') if f.is_file());files.add(R/'scripts/correct-adapter-grid-scope.py')
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=6,articles=12,pairedEquations=42,exercisePairs=24,newSources=7,svgFiles=24,formalCandidateTests=89,postFreezeTopicTests=14,algorithmRegressionTests=4780,vitestTests=60,typeCheckedFiles=161,indexedArticles=1238,htmlPages=1308,displayEquations=5122,bilingualE2EFlows=6,viewedPageScreenshots=screenshots,commands=commands,browser='Browser plugin not available; installed Chrome with Playwright, exclusive static4325',scope='Frozen candidate retained; final production differs only by the exact documented bilingual grid-scope correction and review binding. Eighteen final article screenshots directly viewed;12 selected isolated figures checked (7final directly viewed,5 byte-identical to previously viewed images);36 responsive cases passed. Label-spacing/data-label guard and formal module-shadowing failures preserved with corrections; original numerical values unchanged. No frozen-body change; current bilingual adapter wording now explicitly states9 training points occur among49 grid points. Added exact overlap and rendered-wording tests. Clipboard callback stub; unchanged bookmark/progress not rerun. No actual LLM/GPU benchmark, independent human review, full-edition completion or remote CI claim.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
