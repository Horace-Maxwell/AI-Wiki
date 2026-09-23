"""Bind revalidated objectives without rewriting historical check receipts."""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    out = P/'checkpoint-014e-integrated-objectives.json'; assert not out.exists()
    previous = json.loads((P/'checkpoint-014e-integrated.json').read_text())
    correction = json.loads((P/'objective-repair-014e.json').read_text())
    draft = json.loads((P/'draft-validation-014e-objectives.json').read_text())
    assert draft['status'] == 'passed' and draft['tests'] == 65
    allowed = {name: row for name, row in correction['files'].items() if name.endswith('.json')}
    assert len(allowed) == 7
    for name, digest in previous['files'].items():
        if name in allowed:
            row = allowed[name]
            assert row['before'] == digest == sha(R/row['preserved'])
            assert row['after'] == sha(R/name)
        else: assert sha(R/name) == digest, name
    for name, digest in draft['files'].items(): assert sha(R/name) == digest, name
    settings = json.loads((P/'settings-014e.json').read_text())
    for topic, row in settings.items():
        assert len(row['objectives']) == 2
        assert all(len(goal[lang]) >= 10 for goal in row['objectives'] for lang in ['en', 'zh'])
        assert json.loads((P/f'drafts-014e/{topic}/metadata.json').read_text())[topic]['objectives'] == row['objectives']
    files = {R/name for name in previous['files']} | {R/name for name in draft['files']}
    files.update([Path(__file__), P/'checkpoint-014e-integrated.json', P/'objective-repair-014e.json', P/'draft-validation-014e-objectives.json', P/'draft-tests-014e-objectives.txt', R/'scripts/repair-knowledge-graph-objectives.py'])
    files.update(f for f in (P/'contract-revisions-014e/objectives').rglob('*') if f.is_file())
    result = dict(status='passed', date='2026-09-23', totalTests=79, draftTests=65, figureTests=14,
                  scope='After the actual stage failure, six specific second learning objectives were authored and all65 actual-MDX/metadata checks rerun. Old inputs preserved. Fourteen figure checks and36 browser cases apply to byte-identical code/SVG inputs; no figure rerun claimed. Other original receipts remain historical. Full staged content validation must still pass before freeze.',
                  files={str(f.relative_to(R)): sha(f) for f in sorted(files)})
    with out.open('x') as f: json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print('Current objectives validated; unchanged figure evidence reused with exact bytes.')


if __name__ == '__main__':
    main()
