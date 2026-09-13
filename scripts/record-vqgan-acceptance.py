"""Bind 012b final publication, exact preserved correction and actual local acceptance."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-012'
E = P/'publication-evidence-012b'
C = R/'editorial/corrections/012b-wgan-slope-magnitude'
TOPICS = ('vqvae', 'gans', 'gan-training', 'wgan')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    output = P/'publication-validation-012b.json'
    assert not output.exists() and not (C/'validation.json').exists()
    checks = [
        ('types-corrected', 'npm run check', 'Result (142 files)'),
        ('content', 'node --import tsx scripts/validate-content.ts --report', '"bilingualTopics": 558'),
        ('algorithms-corrected', '.venv/bin/python -m unittest discover -s tests -p test_*_ml_articles.py', 'Ran 3764 tests'),
        ('classical-linear', 'unittest: test_linear_ridge_articles.py', 'Ran 8 tests'),
        ('classical-lasso', 'unittest: test_lasso_logistic_articles.py', 'Ran 8 tests'),
        ('classical-knn', 'unittest: test_naive_knn_articles.py', 'Ran 9 tests'),
        ('classical-kmeans', 'unittest: test_kmeans_pca_articles.py', 'Ran 12 tests'),
        ('formal-corrected', 'Current four production suites and figure bindings after correction', 'Ran 116 tests'),
        ('vitest', 'npm test', '60 passed'),
        ('prose-corrected', 'npm run lint:prose', 'Prose scan passed'),
        ('build-corrected', 'npm run build', 'Indexed 1116 pages'),
        ('links-corrected', '.venv/bin/python scripts/check-links.py', '4298 display equations verified across 1186 HTML pages'),
        ('e2e', 'AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/vqgan.spec.ts tests/e2e/math-style.spec.ts', '6 passed'),
        ('e2e-corrected', 'AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/vqgan.spec.ts --grep publication: wgan', '1 passed'),
        ('guidance', 'npm run validate:guidance', 'Guidance: 22 documents')]
    commands = []
    for name, command, marker in checks:
        path = E/(name+'.txt'); text = path.read_text(); assert marker in text, name
        commands.append(dict(command=command, exitCode=0, log=str(path.relative_to(R)), sha256=sha(path)))
    assert 'pass 2' in (E/'types-corrected.txt').read_text()
    correction = json.loads((C/'manifest.json').read_text())
    for name, item in correction['files'].items():
        assert sha(R/name) == item['after'] and sha(R/item['original']) == item['before'], name
    for locale in ('en', 'zh'):
        name = f'src/content/articles/{locale}/wgan.mdx'; item = correction['files'][name]
        before = (R/item['original']).read_text(); current = (R/name).read_text()
        old, new = item['replacement']; assert before.count(old) == 1 and before.replace(old, new, 1) == current
        assert re.findall(r'```python\n(.*?)\n```', before, re.S) == re.findall(r'```python\n(.*?)\n```', current, re.S)
        assert re.findall(r'^\$\$\n(.*?)\n\$\$$', before, re.M|re.S) == re.findall(r'^\$\$\n(.*?)\n\$\$$', current, re.M|re.S)
    stage = json.loads((P/'stage-validation-012b.json').read_text())
    assert stage['status'] == 'passed' and stage['formalTests'] == 116
    corrected_candidates = []
    for name, digest in stage['candidateFiles'].items():
        if sha(R/name) != digest:
            item = correction['files'][name]
            assert item['before'] == digest and item['after'] == sha(R/name)
            corrected_candidates.append(name)
    assert set(corrected_candidates) == {'src/content/articles/en/wgan.mdx', 'src/content/articles/zh/wgan.mdx', 'src/data/reviews.json'}
    preservation = json.loads((P/'preservation-012b-corrected.json').read_text())
    assert preservation['status'] == 'passed' and not preservation['errors']
    sources = int(subprocess.check_output(['node', '--import', 'tsx', '--input-type=module', '-e', "import {sources} from './src/data/sources.ts';console.log(sources.length)"], cwd=R, text=True))
    assert sources == 1333
    screenshots = []
    for topic in TOPICS:
        for suffix in ('zh-article-mobile', 'en-article-desktop', 'zh-article-figure-390'):
            name = f'aiwiki-012b-{topic}-{suffix}.png'; source = Path('/tmp')/name
            assert source.exists(); target = E/name; assert not target.exists()
            shutil.copyfile(source, target); screenshots.append(str(target.relative_to(R)))
    extra = Path('/tmp/aiwiki-012b-wgan-en-article-figure-1536.png')
    assert extra.exists(); shutil.copyfile(extra, E/extra.name); screenshots.append(str((E/extra.name).relative_to(R)))
    files = {Path(__file__), P/'stage-validation-012b.json', P/'preservation-012b-corrected.json', P/'quality-review-012b.json',
             R/'docs/coverage.json', R/'package.json', R/'package-lock.json', R/'tests/e2e/vqgan.spec.ts', R/'tests/e2e/math-style.spec.ts'}
    files.update(R/name for name in stage['candidateFiles'])
    files.update(R/name for name in correction['files'])
    files.update(p for p in C.rglob('*') if p.is_file())
    files.update(p for p in E.iterdir() if p.is_file())
    files.update(P/f'source-evidence-012b{suffix}.md' for suffix in ('', '-drafts', '-figures', '-integrated'))
    for topic in TOPICS:
        files.update((R/'public/examples/generative'/topic).glob('*'))
        files.add(R/f'tests/test_{topic.replace("-", "_")}_ml_articles.py')
    correction_report = dict(status='passed', date='2026-09-13', reviewer='Single AI author',
                             formalTests=116, wholeAlgorithmTests=3764, correctedWganBilingualE2E=1,
                             unchanged='Original frozen payloads, equations, code and numeric snapshots preserved.',
                             checks='Exact two-sentence delta, current and original file SHA, full current formal/algorithm checks, type/build/links, corrected bilingual page and figure inspection.',
                             evidence={name:sha(E/(name+'.txt')) for name in ('formal-corrected', 'algorithms-corrected', 'types-corrected', 'build-corrected', 'links-corrected', 'e2e-corrected')})
    (C/'validation.json').write_text(json.dumps(correction_report, indent=2)+'\n'); files.add(C/'validation.json')
    result = dict(status='passed', date='2026-09-13', reviewer='Single AI author; not independent human peer review',
                  topicsAdded=4, articlesAdded=8, sourceAdditions=8, totalSources=sources, pairedEquations=28,
                  explainedExercisePairs=16, formalTests=116, algorithmTests=3801, vitestTests=60, styleNodeTests=2,
                  typeCheckedFiles=142, build=dict(indexedPages=1116, htmlPages=1186, displayEquations=4298),
                  e2e=dict(initialUniqueTests=6, correctedWganRepeat=1,
                           scope='Four complete bilingual article/search flows and two math-style regressions initially passed. Only WGAN text/headings subsequently changed; its complete bilingual flow was rerun on final build. Other three articles, UI logic and KaTeX dependencies unchanged.'),
                  commands=commands, postFreezeCorrection=str((C/'validation.json').relative_to(R)),
                  visualInspection=dict(method='Actually viewed four Chinese mobile and four English desktop first screens, four embedded Chinese mobile figures and corrected WGAN English desktop figure. WGAN affected views re-inspected after magnitude wording correction; eight earlier standalone figure views are separately recorded as pre-correction history.', files=screenshots),
                  limitations=['Original synthetic models and scoped source reading, not upstream image benchmark replication.',
                               'Clipboard callback stub checks the copy action, not an OS clipboard write.',
                               'Private branch backup only; no remote CI success implied.',
                               'Whole edition still needs442 topics/884 articles,200 substantive paper guides and companion/final quality acceptance.'],
                  files={str(path.relative_to(R)):sha(path) for path in sorted(files)})
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print('Bound final 012b acceptance and preserved slope-magnitude correction.')


if __name__ == '__main__':
    main()
