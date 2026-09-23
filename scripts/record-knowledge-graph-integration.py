"""Bind the current 014e integrated candidate before isolated publication tests."""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    output = P/'checkpoint-014e-integrated.json'; assert not output.exists()
    files = {Path(__file__), P/'source-evidence-014e-integrated.md', P/'figure-insertion-014e.json', P/'figure-insertion-014e.patch'}
    insertion = json.loads((P/'figure-insertion-014e.json').read_text())['files']
    before = json.loads((P/'checkpoint-014e-drafts.json').read_text())
    for name, digest in before['files'].items():
        if name in insertion:
            row = insertion[name]; text = (R/name).read_text()
            assert sha(R/name) == row['after'] and text.count(row['block']) == 1
            assert hashlib.sha256(text.replace(row['block'], '', 1).encode()).hexdigest() == digest == row['before']
        else: assert sha(R/name) == digest, name
    for name in ['draft-validation-014e-integrated.json', 'checkpoint-014e-figures.json']:
        path = P/name; data = json.loads(path.read_text()); assert data['status'] == 'passed'
        for f, h in data['files'].items(): assert sha(R/f) == h, f
        files.add(path); files.update(R/f for f in data['files'])
    assert json.loads((P/'draft-validation-014e-integrated.json').read_text())['tests'] == 65
    tests = P/'figure-tests-014e-integrated.txt'
    assert 'Ran 14 tests' in tests.read_text() and tests.read_text().rstrip().endswith('OK')
    files.update([tests, P/'draft-tests-014e-integrated.txt'])
    for kind in ['schema', 'prose']:
        path = P/f'{kind}-014e-integrated.json'; data = json.loads(path.read_text()); assert data['status'] == 'passed'
        for row in data['results']: assert sha(R/row.get('path', row.get('file'))) == row['sha256']
        files.add(path)
    for kind in ['mdx', 'literal']:
        path = P/f'{kind}-014e-integrated.txt'; files.add(path)
        assert ('12 files; no implicit executable expressions' in path.read_text()) if kind == 'literal' else path.read_text().count('MDX and KaTeX compiled:') == 12
    result = dict(status='passed', date='2026-09-23', totalTests=79, draftTests=65, figureTests=14,
                  topics=6, articles=12, pairedEquations=37, exercisePairs=24, svgFiles=24,
                  responsiveCases=36, viewedCurrentCaptures=12,
                  scope='Reversible integration; exact MDX programs, strict compilation and source/bilingual structure; actual isolated figure checks. No final article layout, formal candidate freeze, publication or independent human review.',
                  files={str(p.relative_to(R)): sha(p) for p in sorted(files) if p.is_file()})
    with output.open('x') as f: json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print('79 integrated checks bound; no production write.')


if __name__ == '__main__':
    main()
