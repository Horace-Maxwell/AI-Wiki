"""Bind final 012j logs, exact candidate and actually inspected page captures."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';E=P/'publication-evidence-012j'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=P/'publication-validation-012j.json';assert not out.exists();settings=json.loads((P/'settings-012j.json').read_text())
 checks=[('types-final','npm run check','Result (156 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 600'),('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*ml_articles.py'",'Ran 4498 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build-final','npm run build','Indexed 1200 pages'),('links-final','.venv/bin/python scripts/check-links.py','4866 display equations verified across 1270 HTML pages'),('e2e-final','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/tokenization-scaling.spec.ts','4 passed')]
 commands=[]
 for name,cmd,marker in checks:
  path=E/(name+'.txt');assert marker in path.read_text(),name
  commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
 assert 'pass 2' in (E/'types-final.txt').read_text()
 stage=json.loads((P/'stage-validation-012j.json').read_text());assert stage['status']=='passed' and stage['formalTests']==61
 for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
 preserve=json.loads((P/'preservation-012j-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-012j.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1420
 coverage=json.loads((R/'docs/coverage.json').read_text());assert coverage['actual']['bilingualTopics']==600 and coverage['actual']['articles']==1200 and coverage['actual']['paperGuides']==0
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-012j-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name
   assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
 correction=R/'editorial/corrections/012j-inline-code-whitespace'
 old=(correction/'original/global.css').read_bytes();current=(R/'src/styles/global.css').read_bytes();anchor=b'.article-prose :not(pre) > code {\n'
 assert current==old.replace(anchor,anchor+b'  white-space: break-spaces;\n',1)
 with (correction/'validation.json').open('x') as f:json.dump(dict(status='passed',scope='Exact one-property CSS correction; final bilingual E2E verifies actual double-space width and all three viewport sizes. No article or frozen changes. Algorithms/content/Vitest reused from this increment because relevant inputs did not change.',files={str(p.relative_to(R)):sha(p) for p in [R/'src/styles/global.css',R/'tests/e2e/tokenization-scaling.spec.ts',E/'types-final.txt',E/'build-final.txt',E/'links-final.txt',E/'e2e-final.txt']}),f,indent=2);f.write('\n')
 files={Path(__file__),P/'stage-validation-012j.json',P/'preservation-012j-publication.json',P/'quality-review-012j.json',P/'preview-012j.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'requirements-examples.txt',R/'src/styles/global.css',R/'tests/e2e/tokenization-scaling.spec.ts',R/'docs/research/012-tokenization-scaling-publication.md',P/'source-evidence-012j.md',P/'source-evidence-012j-drafts.md',P/'source-evidence-012j-integrated.md'}
 files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir());files.update(p for p in correction.rglob('*') if p.is_file())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author; not independent human review',topics=4,articles=8,pairedEquations=26,exercisePairs=16,newSources=8,svgFiles=16,formalCandidateTests=61,algorithmRegressionTests=4498,vitestTests=60,typeCheckedFiles=156,indexedArticles=1200,htmlPages=1270,displayEquations=4866,bilingualE2EFlows=4,viewedPageScreenshots=screenshots,commands=commands,browser='Browser plugin unavailable; installed Chrome with Playwright on exclusive static port4325',scope='Exact candidate publication and twelve final article screenshots actually inspected. Final CSS preserves inline-code whitespace; earlier build/E2E evidence remains historical. Clipboard callback stub; unchanged bookmark/progress flows not rerun. Actual SentencePiece0.2.1 tiny training and synthetic calculations, no language benchmark or full-edition completion. Remote SHA/CI verified separately.',files={str(p.relative_to(R)):sha(p) for p in sorted(files) if p.is_file()})
 with out.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
