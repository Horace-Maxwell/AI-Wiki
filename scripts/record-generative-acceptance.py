"""Bind completed 011o local publication checks and actual visual observations."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';E=P/'publication-evidence-011o';TOPICS=['generative-models','autoregressive-models']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    output=P/'publication-validation-011o.json';assert not output.exists(),'Preserve prior acceptance'
    checks=[('types','npm run check','0 errors'),
        ('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 550'),
        ('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*_ml_articles.py'",'Ran 3537 tests'),
        ('classical-linear',".venv/bin/python -m unittest discover -s tests -p 'test_linear_ridge_articles.py'",'Ran 8 tests'),
        ('classical-lasso',".venv/bin/python -m unittest discover -s tests -p 'test_lasso_logistic_articles.py'",'Ran 8 tests'),
        ('classical-knn',".venv/bin/python -m unittest discover -s tests -p 'test_naive_knn_articles.py'",'Ran 9 tests'),
        ('classical-kmeans',".venv/bin/python -m unittest discover -s tests -p 'test_kmeans_pca_articles.py'",'Ran 12 tests'),
        ('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),
        ('build','npm run build','Indexed 1100 pages'),
        ('links','.venv/bin/python scripts/check-links.py','4168 display equations'),
        ('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/generative.spec.ts','2 passed ('),
        ('guidance','npm run validate:guidance','Guidance: 22 documents')]
    commands=[]
    for name,cmd,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    shots=[f'{t}-{l}-article-{w}' for t in TOPICS for l,w in [('zh','mobile'),('en','desktop')]]+[f'{t}-zh-article-figure-390' for t in TOPICS]
    for name in shots:
        target=E/(name+'.png');assert not target.exists();shutil.copyfile(f'/tmp/aiwiki-011o-{name}.png',target)
    html=Path('/private/tmp/aiwiki-011o-live-generative-models.html').read_text();title=re.search('<title>(.*?)</title>',html,re.S)[1]
    assert '生成模型：分布、样本与中间的计算' in title
    live=E/'preview.json'
    with live.open('x') as out:json.dump(dict(port=4323,pid=77224,cwd=str(R),HTTP=200,title=title,method='Existing verified listener; successful curl --fail of the new article; no restart or new user tab.'),out,ensure_ascii=False,indent=2);out.write('\n')
    inputs={Path(__file__)}
    for topic in TOPICS:
        inputs.update(R/f'src/content/articles/{lang}/{topic}.mdx' for lang in ['en','zh'])
        inputs.add(R/f'tests/test_{topic.replace(chr(45),chr(95))}_ml_articles.py')
        inputs.update((R/f'public/examples/generative/{topic}').glob('*'));inputs.update((P/topic).glob('*'))
    for name in ['tests/e2e/generative.spec.ts','tests/test_generative_figures.py','tests/test_generative_figure_bindings_ml_articles.py',
        'scripts/render-generative-examples.py','scripts/render-codecs-metrics-examples.py','scripts/render-audio-foundations-examples.py','scripts/render-language-task-examples.py',
        'scripts/render-structured-nlp-examples.py','scripts/check-literal-mdx.mjs','src/content.config.ts','docs/coverage.json',
        'package-lock.json','playwright.config.ts']:
        inputs.add(R/name)
    inputs.update(R/'src/data'/name for name in ['aliases.json','topic-guides.json','reviews.json','sources.ts','checks.ts','relationships.ts'])
    inputs.update(P/name for name in ['stage-validation-011o.json','preservation-011o-publication.json','quality-review-011o.json',
        'source-evidence-011o.md','source-evidence-011o-drafts.md','source-evidence-011o-figures.md',
        'source-downloads-011o.json','page-downloads-011o.json','page-downloads-011o-course.json','page-downloads-011o-taxonomy.json','github-sources-011o.json','github-files-011o.json'])
    inputs.update(E.glob('*'))
    report=dict(status='passed',date='2026-09-13',reviewer='Codex',kind='single-ai-author-local-acceptance',
        topicsAdded=2,articlesAdded=4,sourceAdditions=10,pairedEquations=19,formalTests=59,algorithmTests=3574,
        algorithmGrouping='3537 production ML article tests plus37 legacy classical tests, matching the existing classical runner coverage with all listed groups run in this increment.',
        vitestTests=60,e2eTests=2,typeCheckedFiles=136,build=dict(indexedPages=1100,htmlPages=1170,displayEquations=4168),commands=commands,
        visualInspection=dict(method='Actually viewed four representative final article first screens (each topic Chinese mobile and English desktop) and two Chinese mobile embedded figures, in addition to four representative final standalone SVG screenshots. Other generated screenshots are not claimed as visually inspected. Approved light background, blue emphasis and reading navigation retained; not a pixel-perfect redesign audit.',files=[str((E/(name+'.png')).relative_to(R)) for name in shots]),
        preview=json.loads(live.read_text()),limitations=['Single AI author, not human or independent peer review.',
            'Scoped original sources and synthetic component computations, not real-data generalization or implementations of every generative-model family.',
            'Clipboard tested with a callback stub; not an actual system-clipboard write.',
            'Private working-branch backup only; main unchanged pending the earlier user decision. No remote CI success claimed.',
            'Edition remains incomplete:450 topics/900 articles,200 substantive paper guides, companion depth and final acceptance remain.'],
        files={str(p.relative_to(R)):sha(p) for p in sorted(inputs)})
    with output.open('x') as out:json.dump(report,out,indent=2,ensure_ascii=False);out.write('\n')
    print('Bound 13 successful command logs, 6 viewed screenshots and final 011o publication inputs.')
if __name__=='__main__':main()
