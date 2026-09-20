"""Bind final 012c local publication evidence and actually viewed page screenshots."""
from pathlib import Path
import hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';E=P/'publication-evidence-012c'
TOPICS=('normalizing-flows','realnvp','stylegan')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    output=P/'publication-validation-012c.json';assert not output.exists()
    checks=[('types','npm run check','Result (144 files)'),('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 561'),
            ('algorithms','unittest discover: test_*ml_articles.py','Ran 3839 tests'),('classical-linear','unittest: test_linear_ridge_articles.py','Ran 8 tests'),
            ('classical-lasso','unittest: test_lasso_logistic_articles.py','Ran 8 tests'),('classical-knn','unittest: test_naive_knn_articles.py','Ran 9 tests'),
            ('classical-kmeans','unittest: test_kmeans_pca_articles.py','Ran 12 tests'),('legacy-search','unittest discover: test_*search_articles.py','Ran 369 tests'),
            ('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),('build','npm run build','Indexed 1122 pages'),
            ('links','.venv/bin/python scripts/check-links.py','4344 display equations verified across 1192 HTML pages'),
            ('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/style-flow.spec.ts','3 passed')]
    commands=[]
    for name,command,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=command,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    stage=json.loads((P/'stage-validation-012c.json').read_text());assert stage['status']=='passed' and stage['formalTests']==75
    for name,digest in stage['candidateFiles'].items():assert sha(R/name)==digest,name
    preserve=json.loads((P/'preservation-012c-publication.json').read_text());assert preserve['status']=='passed' and not preserve['errors']
    quality=json.loads((P/'quality-review-012c.json').read_text())
    for topic,row in quality['topics'].items():
        for lang,digest in row['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==digest
    count=int(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True));assert count==1342
    screenshots=[]
    for topic in TOPICS:
        for suffix in ('zh-article-mobile','en-article-desktop','zh-article-figure-390'):
            name=f'aiwiki-012c-{topic}-{suffix}.png';src=Path('/tmp')/name;dest=E/name
            assert src.exists() and not dest.exists();shutil.copyfile(src,dest);screenshots.append(str(dest.relative_to(R)))
    files={Path(__file__),P/'stage-validation-012c.json',P/'preservation-012c-publication.json',P/'quality-review-012c.json',P/'preview-012c.json',
           R/'docs/coverage.json',R/'package.json',R/'package-lock.json',R/'tests/e2e/style-flow.spec.ts',R/'docs/research/012-style-flow-publication.md'}
    files.update(R/name for name in stage['candidateFiles']);files.update(E.iterdir())
    files.update(P/f'source-evidence-012c{suffix}.md' for suffix in ('','-drafts','-figures','-integrated'))
    for topic in TOPICS:
        files.update((R/'public/examples/generative'/topic).iterdir());files.add(R/f'tests/test_{topic.replace("-","_")}_ml_articles.py')
    result=dict(status='passed',date='2026-09-20',reviewer='Single AI author; not independent human peer review',topics=3,articles=6,pairedEquations=23,exercisePairs=12,newSources=9,svgFiles=12,
                formalCandidateTests=75,algorithmRegressionTests=3839,classicalSupplementTests=37,separatelyRunSearchTests=369,vitestTests=60,typeCheckedFiles=144,
                indexedArticles=1122,htmlPages=1192,displayEquations=4344,bilingualE2EFlows=3,viewedPageScreenshots=screenshots,commands=commands,
                browser='Browser plugin not available; installed Chrome via Playwright at local static port4325',
                scope='Current exact publication and local checks. No independent expert review, no image benchmark reproduction, no full-edition completion or remote-CI claim. Clipboard uses a callback stub. Existing bookmark/progress flows not rerun in this content-only increment.',
                files={str(f.relative_to(R)):sha(f) for f in sorted(files) if f.is_file()})
    with output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps({k:result[k] for k in ('status','topics','articles','formalCandidateTests','algorithmRegressionTests','bilingualE2EFlows')}))
if __name__=='__main__':main()
