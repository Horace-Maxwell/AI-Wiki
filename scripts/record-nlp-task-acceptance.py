"""Record completed 011d local acceptance and bind its actual files."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';E=P/'publication-evidence-011d';TOPICS=['text-summarization','question-answering','reading-comprehension','natural-language-inference']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-011d.json';assert not output.exists(),'Preserve the old acceptance'
 checks=[('check','npm run check','0 errors'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 516'),('algorithms','.venv/bin/python scripts/check-classical-examples.py','Ran 2713 tests'),('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1032 pages'),('links','.venv/bin/python scripts/check-links.py','3694 display equations'),('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/nlp-tasks.spec.ts','4 passed')];commands=[]
 for name,cmd,marker in checks:
  path=E/(name+'.txt');assert marker in path.read_text(),name;commands.append({'command':cmd,'exitCode':0,'log':str(path.relative_to(R)),'sha256':sha(path)})
 shots=[f'{t}-{suffix}' for t in TOPICS for suffix in ['zh-article-desktop','en-article-mobile']]+['reading-comprehension-zh-article-figure-390','natural-language-inference-en-article-figure-1536']
 for name in shots:
  target=E/(name+'.png');assert not target.exists();shutil.copyfile(f'/tmp/aiwiki-011d-{name}.png',target)
 html=Path('/tmp/aiwiki-011d-live-reading-comprehension.html').read_text();title=re.search('<title>(.*?)</title>',html,re.S)[1];assert '阅读理解' in title
 inputs=[]
 for topic in TOPICS:
  inputs += [R/f'src/content/articles/{lang}/{topic}.mdx' for lang in ['en','zh']]+[R/f'tests/test_{topic.replace("-","_")}_ml_articles.py']+list((R/f'public/examples/nlp/{topic}').glob('*'))+list((P/topic).glob('*'))
 inputs += [R/name for name in ['tests/e2e/nlp-tasks.spec.ts','tests/test_nlp_task_figures.py','tests/test_nlp_task_figure_bindings_ml_articles.py','scripts/render-nlp-task-examples.py','scripts/render-language-task-examples.py','scripts/render-structured-nlp-examples.py','scripts/check-literal-mdx.mjs','src/content.config.ts','docs/coverage.json','package-lock.json','playwright.config.ts']]
 inputs += [R/'src/data'/name for name in ['aliases.json','topic-guides.json','reviews.json','sources.ts','checks.ts','relationships.ts']]+[P/'stage-validation-011d.json',P/'preservation-011d-publication.json',P/'quality-review-011d.json',P/'source-evidence-011d.md',P/'source-evidence-011d-drafts.md',P/'source-downloads-011d.json']+list(E.glob('*'))
 report={'status':'passed','date':'2026-09-12','reviewer':'Codex','kind':'single-ai-author-local-acceptance','topicsAdded':4,'articlesAdded':8,'sourceAdditions':10,'pairedEquations':24,'formalTests':82,'algorithmTests':2713,'vitestTests':60,'e2eTests':4,'typeCheckedFiles':114,'build':{'indexedPages':1032,'htmlPages':1102,'displayEquations':3694},'commands':commands,'visualInspection':{'method':'Eight final article desktop/mobile screenshots and two embedded figure screenshots actually viewed, in addition to earlier eight standalone figures. Existing approved light/blue reading layout retained; no pixel-perfect claim.','files':[str((E/(name+'.png')).relative_to(R)) for name in shots]},'preview':{'port':4323,'pid':77224,'directory':str(R),'newRouteHTTP':200,'title':title,'method':'Reused the existing process and tabs; new article returned200 without restart.'},'limitations':['Single AI author check, not human or independent peer review.','Scoped original sources and synthetic examples, not full corpus replication or human interpretation experiments.','Clipboard callback uses a stub.','Default-main update remains unauthorized after earlier automatic-review rejection; working-branch private backup only. No remote CI success is claimed.','Edition remains incomplete:484 topics/968 articles,200 substantive paper guides and companion depth/final acceptance still required.'],'files':{str(p.relative_to(R)):sha(p) for p in inputs}}
 with output.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
 print('Saved eight completed command results, ten viewed screenshots and final 011d input bindings.')
if __name__=='__main__':main()
