"""Bind completed 011j local publication checks and actual visual observations."""
from pathlib import Path
import hashlib,json,re,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';E=P/'publication-evidence-011j';TOPICS=['speaker-recognition','speaker-diarization','voice-activity-detection']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    output=P/'publication-validation-011j.json';assert not output.exists(),'Preserve prior acceptance'
    checks=[('types','npm run check','0 errors'),
        ('content','node --import tsx scripts/validate-content.ts --report','"bilingualTopics": 538'),
        ('algorithms',".venv/bin/python -m unittest discover -s tests -p 'test_*_ml_articles.py'",'Ran 3194 tests'),
        ('classical-linear',".venv/bin/python -m unittest discover -s tests -p 'test_linear_ridge_articles.py'",'Ran 8 tests'),
        ('classical-lasso',".venv/bin/python -m unittest discover -s tests -p 'test_lasso_logistic_articles.py'",'Ran 8 tests'),
        ('classical-knn',".venv/bin/python -m unittest discover -s tests -p 'test_naive_knn_articles.py'",'Ran 9 tests'),
        ('classical-kmeans',".venv/bin/python -m unittest discover -s tests -p 'test_kmeans_pca_articles.py'",'Ran 12 tests'),
        ('vitest','npm test','60 passed'),('prose','npm run lint:prose','Prose scan passed'),
        ('build','npm run build','Indexed 1076 pages'),
        ('links','.venv/bin/python scripts/check-links.py','3974 display equations'),
        ('e2e','AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/speaker-vad.spec.ts','3 passed ('),
        ('guidance','npm run validate:guidance','Guidance: 22 documents')]
    commands=[]
    for name,cmd,marker in checks:
        path=E/(name+'.txt');assert marker in path.read_text(),name
        commands.append(dict(command=cmd,exitCode=0,log=str(path.relative_to(R)),sha256=sha(path)))
    shots=[f'{t}-{l}-article-{w}' for t in TOPICS for l,w in [('zh','mobile'),('en','desktop')]]+[f'{t}-zh-article-figure-390' for t in TOPICS]
    for name in shots:
        target=E/(name+'.png');assert not target.exists();shutil.copyfile(f'/tmp/aiwiki-011j-{name}.png',target)
    html=Path('/private/tmp/aiwiki-011j-live-speaker-recognition.html').read_text();title=re.search('<title>(.*?)</title>',html,re.S)[1]
    assert '说话人识别：注册、评分与身份判断' in title
    live=E/'preview.json'
    with live.open('x') as out:json.dump(dict(port=4323,pid=77224,cwd=str(R),HTTP=200,title=title,method='Existing verified listener; successful curl --fail of the new article; no restart or new user tab.'),out,ensure_ascii=False,indent=2);out.write('\n')
    inputs={Path(__file__)}
    for topic in TOPICS:
        inputs.update(R/f'src/content/articles/{lang}/{topic}.mdx' for lang in ['en','zh'])
        inputs.add(R/f'tests/test_{topic.replace(chr(45),chr(95))}_ml_articles.py')
        inputs.update((R/f'public/examples/audio/{topic}').glob('*'));inputs.update((P/topic).glob('*'))
    for name in ['tests/e2e/speaker-vad.spec.ts','tests/test_speaker_vad_figures.py','tests/test_speaker_vad_figure_bindings_ml_articles.py',
        'scripts/render-speaker-vad-examples.py','scripts/render-audio-foundations-examples.py','scripts/render-language-task-examples.py',
        'scripts/render-structured-nlp-examples.py','scripts/check-literal-mdx.mjs','src/content.config.ts','docs/coverage.json',
        'package-lock.json','playwright.config.ts']:
        inputs.add(R/name)
    inputs.update(R/'src/data'/name for name in ['aliases.json','topic-guides.json','reviews.json','sources.ts','checks.ts','relationships.ts'])
    inputs.update(P/name for name in ['stage-validation-011j.json','preservation-011j-publication.json','quality-review-011j.json',
        'source-evidence-011j.md','source-evidence-011j-drafts.md','source-evidence-011j-figures.md',
        'source-downloads-011j.json','source-downloads-011j-xvectors.json','github-sources-011j-webrtc.json','github-sources-011j.json','github-files-011j.json'])
    inputs.update(E.glob('*'))
    report=dict(status='passed',date='2026-09-13',reviewer='Codex',kind='single-ai-author-local-acceptance',
        topicsAdded=3,articlesAdded=6,sourceAdditions=11,pairedEquations=22,formalTests=82,algorithmTests=3231,
        algorithmGrouping='3194 production ML article tests plus37 legacy classical tests, matching the existing classical runner coverage without rerunning unchanged tests.',
        vitestTests=60,e2eTests=3,typeCheckedFiles=126,build=dict(indexedPages=1076,htmlPages=1146,displayEquations=3974),commands=commands,
        visualInspection=dict(method='Actually viewed six representative final article first-screen screenshots (each topic Chinese mobile and English desktop) and three Chinese mobile embedded figures, in addition to six representative standalone SVG screenshots. Other generated screenshots are not claimed as visually inspected. Approved light background, blue emphasis and reading navigation retained; not a pixel-perfect redesign audit.',files=[str((E/(name+'.png')).relative_to(R)) for name in shots]),
        preview=json.loads(live.read_text()),limitations=['Single AI author, not human or independent peer review.',
            'Scoped original sources and synthetic component computations, not trained speaker/VAD models or corpus recognition benchmarks.',
            'Clipboard tested with a callback stub; not an actual system-clipboard write.',
            'Private working-branch backup only; main unchanged pending the earlier user decision. No remote CI success claimed.',
            'Edition remains incomplete:462 topics/924 articles,200 substantive paper guides, companion depth and final acceptance remain.'],
        files={str(p.relative_to(R)):sha(p) for p in sorted(inputs)})
    with output.open('x') as out:json.dump(report,out,indent=2,ensure_ascii=False);out.write('\n')
    print('Bound 13 successful command logs, 9 viewed screenshots and final 011j publication inputs.')
if __name__=='__main__':main()
