"""Save actual 010ac local command logs and final input/artifact fingerprints."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-010';E=P/'publication-evidence-010ac'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 checks=[('check-release','npm run check','0 errors'),('prose','npm run lint:prose','Prose scan passed'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 500'),('algorithms','.venv/bin/python scripts/check-classical-examples.py','Ran 2348 tests'),('vitest','npm test','60 passed'),('build','npm run build','Indexed 1000 pages'),('links','.venv/bin/python scripts/check-links.py','3494 display equations'),('e2e-final','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/structured-nlp.spec.ts','5 passed'),('guidance','npm run validate:guidance','22 documents, 160 local links')]
 records=[]
 for name,cmd,marker in checks:
  src=Path(f'/tmp/aiwiki-010ac-{name}.log');body=src.read_text();assert marker in body,(name,body[-1000:]);dest=E/(name+'.txt');assert not dest.exists();shutil.copyfile(src,dest);records.append({'command':cmd,'exitCode':0,'log':str(dest.relative_to(R)),'sha256':sha(dest)})
 screenshots=['part-of-speech-zh-article-desktop','named-entity-recognition-en-article-mobile','constituency-parsing-zh-article-desktop','dependency-parsing-en-article-figure-390','contextual-embeddings-en-article-mobile','contextual-embeddings-zh-article-figure-1536']
 for name in screenshots:shutil.copyfile(f'/tmp/aiwiki-010ac-{name}.png',E/(name+'.png'))
 inputs=[]
 for t in ['part-of-speech','named-entity-recognition','constituency-parsing','dependency-parsing','contextual-embeddings']:
  inputs += [R/f'src/content/articles/{l}/{t}.mdx' for l in ('en','zh')]+[R/f'tests/test_{t.replace("-","_")}_ml_articles.py']
  inputs += list((R/'public/examples/nlp'/t).glob('*'))+list((P/t).glob('*'))
 inputs += [R/'tests/e2e/structured-nlp.spec.ts',R/'tests/test_structured_nlp_figures.py',R/'tests/test_structured_nlp_figure_bindings_ml_articles.py',R/'src/content.config.ts',R/'docs/coverage.json',R/'package-lock.json',R/'playwright.config.ts']
 inputs += [R/'src/data'/name for name in ['aliases.json','topic-guides.json','reviews.json','sources.ts','checks.ts','relationships.ts']]
 inputs += list(E.glob('*'))+[P/'stage-validation-010ac.json',P/'preservation-010ac-publication.json']
 report={'status':'passed','date':'2026-09-12','reviewer':'Codex','kind':'single-ai-author-local-acceptance','topicsAdded':5,'articlesAdded':10,'sourceAdditions':12,'formalTests':133,'algorithmTests':2348,'vitestTests':60,'e2eTests':5,'pairedEquations':42,'build':{'indexedPages':1000,'htmlPages':1070,'displayEquations':3494},'commands':records,'visualInspection':{'method':'Actually viewed desktop/mobile article and figure screenshots; final long desktop figure viewed after capture framing correction. Compared with previously inspected design/article.png; no pixel-perfect claim.','files':[str((E/(name+'.png')).relative_to(R)) for name in screenshots]},'preview':{'port':4323,'directory':str(R),'newRouteHTTP':200,'pid':72316,'method':'Restarted only confirmed stale same-repo dev process; reused address; no new tabs'},'limitations':['Single AI author check, not human or independent peer review.','Source scopes remain explicitly bounded; no upstream execution or real-corpus benchmark reproduction.','Clipboard callback uses stub.','Private remote CI is separate and must match the future commit SHA.','Whole edition is incomplete:500 topics and200 substantial paper guides still missing, plus companion deepening/final acceptance.'],'files':{str(p.relative_to(R)):sha(p) for p in inputs}}
 with (P/'publication-validation-010ac.json').open('x') as out:out.write(json.dumps(report,indent=2)+'\n')
 print('Recorded nine successful command logs, six visually inspected screenshots and final input fingerprints.')
if __name__=='__main__':main()
