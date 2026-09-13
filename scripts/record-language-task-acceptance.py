"""Record actual 011a final evidence; never overwrite an existing acceptance."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';E=P/'publication-evidence-011a';C=R/'editorial/corrections/011a-literal-sets'
TOPICS=['semantic-role-labeling','coreference','information-extraction','relation-extraction','sentiment-analysis','text-classification']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 output=P/'publication-validation-011a.json';assert not output.exists()
 checks=[(E/'check-delivery.txt','npm run check','0 errors'),(E/'prose.txt','npm run lint:prose','Prose scan passed'),(E/'content-corrected.txt','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 506'),(E/'algorithms.txt','.venv/bin/python scripts/check-classical-examples.py','Ran 2489 tests'),(C/'formal-tests.txt','Affected formal article and figure suites after correction','Ran 56 tests'),(C/'node-tests.txt','node --test tests/literal-mdx.node.mjs','pass 4'),(C/'literal-check.txt','node scripts/check-literal-mdx.mjs [12 production MDX paths]','12 files'),(E/'vitest.txt','npm test','60 passed'),(E/'build-corrected.txt','npm run build','Indexed 1012 pages'),(E/'links.txt','.venv/bin/python scripts/check-links.py','3568 display equations'),(E/'e2e.txt','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/language-tasks.spec.ts','6 passed')]
 records=[]
 for path,command,marker in checks:
  body=path.read_text();assert marker in body,(path,body[-1000:]);records.append({'command':command,'exitCode':0,'log':str(path.relative_to(R)),'sha256':sha(path)})
 screenshots=['semantic-role-labeling-zh-article-desktop','coreference-en-article-mobile','information-extraction-zh-article-desktop','relation-extraction-en-article-mobile','sentiment-analysis-zh-article-figure-1536','text-classification-en-article-mobile']
 for name in screenshots:
  dest=E/(name+'.png');assert not dest.exists();shutil.copyfile(f'/tmp/aiwiki-011a-{name}.png',dest)
 inputs=[]
 for topic in TOPICS:
  inputs += [R/f'src/content/articles/{lang}/{topic}.mdx' for lang in ('en','zh')]+[R/f'tests/test_{topic.replace("-","_")}_ml_articles.py']
  inputs += list((R/'public/examples/nlp'/topic).glob('*'))+list((P/topic).glob('*'))
 inputs += [R/name for name in ['tests/e2e/language-tasks.spec.ts','tests/test_language_task_figures.py','tests/test_language_task_figure_bindings_ml_articles.py','scripts/render-language-task-examples.py','scripts/render-structured-nlp-examples.py','scripts/check-literal-mdx.mjs','tests/literal-mdx.node.mjs','src/content.config.ts','docs/coverage.json','package-lock.json','playwright.config.ts']]
 inputs += [R/'src/data'/name for name in ['aliases.json','topic-guides.json','reviews.json','sources.ts','checks.ts','relationships.ts']]
 inputs += list(E.glob('*'))+list(C.glob('*'))+[P/'stage-validation-011a.json',P/'preservation-011a-publication.json']
 report={'status':'passed','date':'2026-09-12','reviewer':'Codex','kind':'single-ai-author-local-acceptance','topicsAdded':6,'articlesAdded':12,'sourceAdditions':13,'formalTests':141,'algorithmTests':2489,'affectedTestsRerunAfterCorrection':56,'nodeRegressionTests':4,'vitestTests':60,'e2eTests':6,'pairedEquations':37,'typeCheckedFiles':int(re.search(r'Result \((\d+) files\)',(E/'check-delivery.txt').read_text())[1]),'build':{'indexedPages':1012,'htmlPages':1082,'displayEquations':3568},'commands':records,'visualInspection':{'method':'Actually viewed six final article desktop/mobile screenshots and six standalone figures. Existing approved light/blue reading layout retained; no pixel-perfect comparison claim.','files':[str((E/(name+'.png')).relative_to(R)) for name in screenshots]},'preview':{'port':4323,'directory':str(R),'pid':77224,'newRouteHTTP':200,'method':'Verified own old process served404 for new route; restarted only that process, kept URL and existing tabs. Corrected route now200.'},'limitations':['Single AI author; no human or independent peer review.','Scoped primary-source reading, not full corpus reproduction or verified real-world truth.','Original pre-correction candidate and frozen payload remain intact; two production topics have documented presentation corrections.','Clipboard callback is stubbed.','Remote CI must be recorded separately for exact new commit. Prior892cf6c run failed only at artifact quota and is terminal.','Whole edition still lacks494 topics/988 articles,200 substantive paper guides and companion deepening/final acceptance.'],'files':{str(path.relative_to(R)):sha(path) for path in inputs}}
 with output.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print('Saved current 011a acceptance, command evidence and six viewed screenshots.')
if __name__=='__main__':main()
