"""Bind final 012a publication and KaTeX correction evidence without altering content."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';E=P/'publication-evidence-012a'
TOPICS=('pixelcnn','variational-autoencoders','elbo','reparameterization')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    output=P/'publication-validation-012a.json';assert not output.exists()
    checks=[
        ('types-corrected','npm run check','Result (140 files)'),
        ('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 554'),
        ('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*_ml_articles.py'",'Ran 3648 tests'),
        ('classical-linear',".venv/bin/python -m unittest discover -s tests -p 'test_linear_ridge_articles.py'",'Ran 8 tests'),
        ('classical-lasso',".venv/bin/python -m unittest discover -s tests -p 'test_lasso_logistic_articles.py'",'Ran 8 tests'),
        ('classical-knn',".venv/bin/python -m unittest discover -s tests -p 'test_naive_knn_articles.py'",'Ran 9 tests'),
        ('classical-kmeans',".venv/bin/python -m unittest discover -s tests -p 'test_kmeans_pca_articles.py'",'Ran 12 tests'),
        ('formal-corrected','Actual production four article suites and figure bindings after style correction','Ran 111 tests'),
        ('vitest-corrected','npm test','60 passed'),
        ('prose-corrected','npm run lint:prose','Prose scan passed'),
        ('build-corrected','npm run build','Indexed 1108 pages'),
        ('links-corrected','.venv/bin/python scripts/check-links.py','4242 display equations'),
        ('e2e-corrected','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/variational.spec.ts tests/e2e/math-style.spec.ts','6 passed (40.2s)'),
        ('guidance','npm run validate:guidance','Guidance: 22 documents')]
    commands=[]
    for name,cmd,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    assert 'pass 2' in (E/'types-corrected.txt').read_text()
    stage=json.loads((P/'stage-validation-012a.json').read_text());assert stage['formalTests']==111 and stage['status']=='passed'
    for path,digest in stage['candidateFiles'].items():assert sha(R/path)==digest,('Candidate changed',path)
    preservation=json.loads((P/'preservation-012a-publication.json').read_text());assert preservation['status']=='passed' and not preservation['errors']
    sources=subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(sources.length)"],cwd=R,text=True).strip()
    assert sources=='1325',sources
    files={Path(__file__)}
    shots=[f'{t}-{l}-article-{w}' for t in TOPICS for l,w in [('zh','mobile'),('en','desktop')]]
    shots += [f'{t}-zh-article-figure-390' for t in TOPICS]
    for name in shots:
        target=E/(name+'.png');assert not target.exists();shutil.copyfile('/private/tmp/aiwiki-012a-'+name+'.png',target)
    target=E/'inline-formula-corrected-390.png';assert not target.exists();shutil.copyfile('/private/tmp/aiwiki-012a-inline-formula-corrected-390.png',target)
    html=Path('/private/tmp/aiwiki-012a-live-pixelcnn.html').read_text();title=re.search('<title>(.*?)</title>',html,re.S)[1];assert 'PixelCNN：模型究竟可以看哪些像素' in title
    with (E/'preview.json').open('x') as f:json.dump(dict(port=4323,pid=77224,cwd=str(R),HTTP=200,title=title,method='Existing listener and curl --fail, no new user tabs or restart.'),f,ensure_ascii=False,indent=2);f.write('\n')
    for t in TOPICS:
        files.update(R/f'src/content/articles/{l}/{t}.mdx' for l in ('en','zh'))
        files.add(R/f'tests/test_{t.replace("-","_")}_ml_articles.py')
        files.update((P/t).glob('*'));files.update((R/'public/examples/generative'/t).glob('*'))
    for name in ['package.json','package-lock.json','requirements-examples.txt','playwright.config.ts','src/content.config.ts','src/layouts/Shell.astro','src/styles/global.css','docs/coverage.json','tests/katex-version.node.mjs','tests/e2e/math-style.spec.ts','tests/e2e/variational.spec.ts','tests/test_variational_figures.py','tests/test_variational_figure_bindings_ml_articles.py','scripts/render-variational-examples.py','scripts/render-codecs-metrics-examples.py','scripts/render-audio-foundations-examples.py','scripts/render-language-task-examples.py','scripts/render-structured-nlp-examples.py','scripts/verify-variational-publication.py']:files.add(R/name)
    files.update(R/'src/data'/name for name in ['sources.ts','checks.ts','relationships.ts','aliases.json','topic-guides.json','reviews.json'])
    files.update(P/name for name in ['stage-validation-012a.json','preservation-012a-publication.json','quality-review-012a.json','source-evidence-012a.md','source-evidence-012a-drafts.md','source-evidence-012a-figures.md','source-evidence-012a-integrated.md','source-downloads-012a.json','page-downloads-012a.json','github-sources-012a.json','github-files-012a.json'])
    files.update(f for f in (P/'katex-style-correction').rglob('*') if f.is_file());files.update(E.glob('*'))
    report=dict(status='passed',date='2026-09-13',reviewer='Codex',kind='single-ai-author-local-acceptance',topicsAdded=4,articlesAdded=8,sourceAdditions=6,totalSources=1325,pairedEquations=37,explainedExercisePairs=16,formalTests=111,algorithmTests=3685,vitestTests=60,styleNodeTests=2,e2eTests=6,typeCheckedFiles=140,build=dict(indexedPages=1108,htmlPages=1178,displayEquations=4242),commands=commands,
        algorithmReuse='3648 production ML plus37 legacy classical tests ran before the CSS-only dependency alignment. Their Python code/tests and environment were unchanged; candidate bytes and baseline files are verified preserved. The four-topic111 formal group was also rerun after the correction. Final type/build/link/UI evidence uses corrected logs.',
        visualInspection=dict(method='Actually viewed all four topics Chinese mobile and English desktop first screens, four Chinese mobile embedded figures and one corrected mobile inline-formula closeup. Other generated screenshots not claimed viewed. Light backgrounds, blue navigation and responsive technical-reading layout retained.',files=[str((E/(n+'.png')).relative_to(R)) for n in shots]+[str(target.relative_to(R))]),
        correction=dict(problem='KaTeX HTML0.16.47 with CSS0.18.5 left .base unstyled and detached a superscript on mobile.',fix='Pin root KaTeX to existing renderer0.16.47, deduplicate identical packages, add npm-check version guard and browser geometry regression.',evidence='New inline-power regression failed on the old static build and passed after correction; second regression checks16 old/new bilingual pages.',priorEvidence='Initial type/build/E2E logs and old manifests/screenshots preserved, not relabeled as having covered the defect.'),
        limitations=['Single AI author, not independent human peer review.','Scoped source reading and original synthetic experiments, not upstream image benchmark replication.','Clipboard callback stub, not an actual OS clipboard write.','Private branch backup only; main unchanged and no remote CI success implied.','Full edition still needs446 topics/892 articles,200 substantive paper guides, companion depth and final substantive acceptance.'],
        files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with output.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print('Bound final checks,13 actually viewed screenshots and current publication/KaTeX correction inputs.')
if __name__=='__main__':main()
