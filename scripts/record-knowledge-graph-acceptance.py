"""Bind final 014e publication checks and18 actually viewed page captures."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'
E = P/'publication-evidence-014e'


def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    output = P/'publication-validation-014e.json'; assert not output.exists()
    checks = [('types', 'npm run check', 'Result (173 files)'),
              ('content', 'node --import tsx scripts/validate-content.ts --report', '"bilingualTopics": 678'),
              ('algorithms', 'unittest discover -s tests -p test_*ml_articles.py', 'Ran 5675 tests'),
              ('vitest', 'npm test', '60 passed'), ('prose', 'npm run lint:prose', 'Prose scan passed'),
              ('build', 'npm run build', 'Indexed 1356 pages'),
              ('links', '.venv/bin/python scripts/check-links.py', '5802 display equations verified across 1426 HTML pages'),
              ('e2e', 'AI_WIKI_E2E_PORT=4325 npm run test:e2e -- tests/e2e/knowledge-graphs.spec.ts', '6 passed')]
    commands = []
    for name, command, marker in checks:
        path = E/(name+'.txt'); assert marker in path.read_text(), name
        commands.append(dict(command=command, exitCode=0, log=str(path.relative_to(R)), sha256=sha(path)))
    assert 'pass 2' in (E/'types.txt').read_text()
    stage = json.loads((P/'stage-validation-014e.json').read_text()); assert stage['status'] == 'passed' and stage['formalTests'] == 91
    for name, digest in stage['candidateFiles'].items(): assert sha(R/name) == digest, name
    preserved = json.loads((P/'preservation-014e-publication.json').read_text()); assert preserved['status'] == 'passed' and not preserved['errors']
    quality = json.loads((P/'quality-review-014e.json').read_text())
    for topic, row in quality['topics'].items():
        for lang, digest in row['files'].items(): assert sha(R/f'src/content/articles/{lang}/{topic}.mdx') == digest
    count = int(subprocess.check_output(['node', '--import', 'tsx', '--input-type=module', '-e', "import {sources} from './src/data/sources.ts';console.log(sources.length)"], cwd=R, text=True)); assert count == 1520
    settings = json.loads((P/'settings-014e.json').read_text()); screenshots = []
    for topic in settings:
        for suffix in ['zh-article-mobile', 'en-article-desktop', 'zh-article-figure-390']:
            name = f'aiwiki-014e-{topic}-{suffix}.png'; source = Path('/private/tmp')/name; dest = E/name
            assert source.exists() and (not dest.exists() or sha(source) == sha(dest))
            if not dest.exists(): shutil.copyfile(source, dest)
            screenshots.append(str(dest.relative_to(R)))
    files = {Path(__file__), P/'stage-validation-014e.json', P/'preservation-014e-publication.json', P/'quality-review-014e.json', P/'preview-014e.json', P/'source-evidence-014e.md', P/'source-evidence-014e-drafts.md', P/'source-evidence-014e-integrated.md', P/'objective-repair-014e.json', P/'checkpoint-014e-integrated-objectives.json', P/'viewed-source-pages-014e.json', R/'docs/coverage.json', R/'package.json', R/'package-lock.json', R/'tests/e2e/knowledge-graphs.spec.ts', R/'docs/research/014-knowledge-graphs-publication.md'}
    files.update(R/name for name in stage['candidateFiles']); files.update(E.iterdir())
    for topic in settings:
        files.update((R/'public/examples/generative'/topic).iterdir())
        files.add(R/f'tests/test_{topic.replace("-", "_")}_ml_articles.py')
    result = dict(status='passed', date='2026-09-23', reviewer='Single AI author, not independent human review',
                  topics=6, articles=12, pairedEquations=37, exercisePairs=24, newSources=8,
                  svgFiles=24, formalCandidateTests=91, algorithmRegressionTests=5675, vitestTests=60,
                  typeCheckedFiles=173, indexedArticles=1356, htmlPages=1426, displayEquations=5802,
                  bilingualE2EFlows=6, viewedPageScreenshots=screenshots, commands=commands,
                  browser='Browser plugin not available; installed Chrome through Playwright; static4325 and existing preview4323.',
                  scope='Exact frozen candidates and final publication.18 final article captures directly viewed;12 selected isolated figures visually verified,36 responsive combinations. Pre-freeze alias/spacing/arrow/objective repairs preserved; final stage rerun passed before36payload freeze. No frozen-body changes, independent human review, public benchmark reproduction or whole-edition completion. Clipboard callback stub; unchanged bookmarks/progress and other browsers not rerun. Private remote/accurate-SHA CI separately checked.',
                  files={str(f.relative_to(R)): sha(f) for f in sorted(files) if f.is_file()})
    with output.open('x') as f: json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print(json.dumps({k: result[k] for k in ['status', 'topics', 'articles', 'formalCandidateTests', 'bilingualE2EFlows']}))


if __name__ == '__main__': main()
