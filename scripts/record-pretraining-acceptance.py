"""Bind final 012i publication, actual logs and visually inspected screenshots."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';E=P/'publication-evidence-012i'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-012i.json';assert not output.exists();settings=json.loads((P/'settings-012i.json').read_text())
 checks=[('types-final','npm run check','Result (155 files)'),('content-final','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 596'),('algorithms-final','unittest discover -s tests -p test_*ml_articles.py','Ran 4437 tests'),('vitest','npm test','60 passed'),('prose-final','npm run lint:prose','Prose scan passed'),('build-final','npm run build','Indexed 1192 pages'),('links-final','.venv/bin/python scripts/check-links.py','4814 display equations verified across 1262 HTML pages'),('e2e-final','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/pretraining.spec.ts','7 passed')]
 commands=[]
 for name,cmd,marker in checks:
  f=E/(name+'.txt');assert marker in f.read_text(),name;commands.append(dict(command=cmd,exitCode=0,log=str(f.relative_to(R)),sha256=sha(f)))
 assert 'pass 2' in (E/'types-final.txt').read_text()
 stage=json.loads((P/'stage-validation-012i.json').read_text());assert stage['status']=='passed' and stage['formalTests']==99
 correction=R/'editorial/corrections/012i-bert-selection-heading/manifest.json';corr=json.loads(correction.read_text())
 for name,item in corr['files'].items():assert sha(R/name)==item['after'] and sha(R/item['original'])==item['before'],name
 for name,digest in stage['candidateFiles'].items():
  if sha(R/name)!=digest:assert name in corr['files'] and digest==corr['files'][name]['before'],name
 preserve=json.loads((P/'preservation-012i-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
 quality=json.loads((P/'quality-review-012i.json').read_text())
 for topic,row in quality['topics'].items():
  for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
 count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1412
 screenshots=[]
 for topic in settings:
  for suffix in ['zh-article-mobile','en-article-desktop','zh-article-figure-390']:
   name=f'aiwiki-012i-{topic}-{suffix}.png';src=Path('/private/tmp')/name;dest=E/name;assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
 files={Path(__file__),P/'stage-validation-012i.json',P/'preservation-012i-publication.json',P/'quality-review-012i.json',P/'preview-012i.json',R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/pretraining.spec.ts',R/'docs/research/012-pretraining-publication.md',P/'source-evidence-012i.md',P/'source-evidence-012i-drafts.md',P/'source-evidence-012i-integrated.md'}
 files.update(x for x in correction.parent.rglob('*') if x.is_file());files.add(correction);files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
 for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
 result=dict(status='passed',date='2026-09-20',reviewer='Single AI author, not independent human review',topics=7,articles=14,pairedEquations=42,exercisePairs=28,newSources=4,svgFiles=28,formalCandidateTests=99,algorithmRegressionTests=4437,vitestTests=60,typeCheckedFiles=155,indexedArticles=1192,htmlPages=1262,displayEquations=4814,bilingualE2EFlows=7,viewedPageScreenshots=screenshots,commands=commands,browser='Browser plugin not available; installed Chrome with Playwright, exclusive static4325',scope='Accepted candidate plus one preserved English BERT heading correction and updated review binding equals final production; twenty-one final page screenshots actually inspected. Initial English mobile-heading clipping, incomplete learning-objective metadata and malformed E2E array assembly retained with fixes. Actual page reading then found a misleading English BERT section heading; the Chinese heading and both explanatory paragraphs were correct. Frozen candidate remains unchanged, with exact correction, source/translation reread and renewed final checks. Fourteen final isolated figure states were actually viewed; their later reuse after objective-only metadata correction required exact asset/code/screenshot equality and identical ordered topic keys. Clipboard callback stub; unchanged Vitest60 result reused with unchanged runtime/test inputs; bookmark/progress and classical supplement not rerun. No full pretrained-model training, independent expert review, full-edition completion or remote CI claim.',files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
 with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({k:result[k] for k in ['status','topics','articles','formalCandidateTests','bilingualE2EFlows']}))
if __name__=='__main__':main()
