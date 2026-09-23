"""Bind current 014e bilingual draft evidence; no freeze or publication."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    output = P/'checkpoint-014e-drafts.json'
    assert not output.exists()
    files = {Path(__file__), P/'settings-014e.json', P/'source-evidence-014e-drafts.md',
             P/'source-evidence-014e.md', P/'draft-preparation-014e.json', P/'draft-spacing-014e.json'}
    settings = json.loads((P/'settings-014e.json').read_text())
    report = json.loads((P/'draft-validation-014e-reviewed.json').read_text())
    assert report['status'] == 'passed' and report['tests'] == 65 and report['pairedEquations'] == 37
    for name, digest in report['files'].items():
        assert sha(R/name) == digest, name
    files.update(R/name for name in report['files'])
    for prefix in ['schema', 'prose']:
        path = P/f'{prefix}-014e-reviewed.json'
        data = json.loads(path.read_text()); assert data['status'] == 'passed'
        for row in data['results']:
            assert sha(R/row.get('path', row.get('file'))) == row['sha256']
        files.add(path)
    mdx = P/'mdx-014e-reviewed.txt'
    assert mdx.read_text().count('MDX and KaTeX compiled:') == 12
    literal = P/'literal-014e-reviewed.txt'
    assert '12 files; no implicit executable expressions' in literal.read_text()
    aliases = P/'aliases-014e-initial.txt'
    assert '6 files passed' in aliases.read_text()
    files.update([mdx, literal, aliases, P/'draft-tests-014e-reviewed.txt', P/'draft-validation-014e-reviewed.json'])
    # Preserve initial execution output; final report binds its separate inputs.
    initial_log = P/'draft-tests-014e-initial.txt'
    assert not initial_log.exists()
    shutil.copyfile('/private/tmp/aiwiki-014e-draft-tests.txt', initial_log)
    files.add(initial_log)
    prior = json.loads((P/'checkpoint-014e-preflight.json').read_text())
    for name, digest in prior['files'].items():
        if name == 'editorial/pending-014/settings-014e.json':
            assert sha(P/'contract-revisions-014e/initial/settings-014e.json') == digest
        else:
            assert sha(R/name) == digest, name
    topics = {}
    for topic, row in settings.items():
        folder = P/'drafts-014e'/topic
        topics[topic] = dict(files={lang: sha(folder/(lang+'.mdx')) for lang in ['en', 'zh']},
                             pairedEquations=row['formulas'], exercisePairs=4,
                             status='written; AI author draft checks only')
        files.update(folder.iterdir())
        assert not (R/f'src/content/articles/en/{topic}.mdx').exists()
    changed = set(subprocess.check_output(['git', 'diff', '--name-only'], cwd=R, text=True).splitlines())
    assert changed <= {'editorial/pending-014/NEXT.md', 'editorial/pending-014/settings-014e.json'}, changed
    data = dict(status='draft-checks-passed', date='2026-09-23', baseline='0be2440a270294a58de9f0ff1b7a49c6e6664a55',
                reviewer='Single AI author; not independent human review', topics=topics,
                articles=12, pairedEquations=37, exercisePairs=24, originalPrograms=6,
                actualMdxTests=65, uniqueCandidateSources=8, publishedIncrement=0,
                scope='Complete bilingual written drafts, current production schema/prose patterns, strict MDX/KaTeX compilation and literal-expression checks. Formula/code/source/exercise matching and actual program outputs checked. No figures, static HTML/browser review, final formal candidates, freezing or publication. Prior preflight contract and initial prose preserved; no old production files changed.',
                files={str(f.relative_to(R)): sha(f) for f in sorted(files) if f.is_file()})
    with output.open('x') as f:
        json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
    print(json.dumps({k: data[k] for k in ['status', 'articles', 'actualMdxTests', 'pairedEquations', 'publishedIncrement']}))


if __name__ == '__main__':
    main()
