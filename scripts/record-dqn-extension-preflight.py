"""Bind executed 015a prototype checks, corrections and scoped readings to exact files."""
from pathlib import Path
import ast
import hashlib
import json
import platform
import subprocess
import numpy as np

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
BASE = '40cbec15be580db631034251963d087fcea7f05c'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target = P / 'checkpoint-015a-preflight.json'
    assert not target.exists()
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == BASE
    settings = json.loads((P / 'settings-015a.json').read_text())
    catalogue = {line.split('|')[0] for line in (R / 'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
    existing = json.loads(subprocess.check_output(['node', '--import', 'tsx', '--input-type=module', '-e',
        "import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"], cwd=R, text=True))
    old_ids = {s['id'] for s in existing}
    sources, outputs = {}, {}
    footer = "\n\nif __name__ == '__main__':\n    import json\n    print(json.dumps(demo(), indent=2, allow_nan=False))\n"
    for topic, spec in settings.items():
        assert topic in catalogue
        assert set(spec['prerequisites'] + spec['related']) <= catalogue
        assert len(spec['objectives']) == 2 and len(spec['sources']) >= 2
        for lang in ['en', 'zh']:
            assert not (R / f'src/content/articles/{lang}/{topic}.mdx').exists()
        for source in spec['sources']:
            assert source['id'] not in old_ids
            if source['id'] in sources:
                assert sources[source['id']] == source
            sources[source['id']] = source
        name = spec['module']
        path = P / f'preflight-015a/{name}.py'
        ast.parse(path.read_text())
        common = (P / 'program-templates-015a/network.py').read_text() if name == 'double' else ''
        assert path.read_text() == common + (P / f'program-templates-015a/{name}.py').read_text() + footer
        original = P / f'preflight-015a/{name}.stdout.txt'
        suffix = '.final.stdout.txt' if name == 'prioritized' else '.reviewed.stdout.txt' if name == 'categorical' else '.stdout.txt'
        reviewed = P / f'preflight-015a/{name}{suffix}'
        assert original.read_bytes() == reviewed.read_bytes()
        outputs[P / f'preflight-015a/{name}.stdout.json'] = json.loads(reviewed.read_text())
    assert (P / 'program-templates-015a/network.py').read_bytes() == (R / 'editorial/pending-014/program-templates-014j/network.py').read_bytes()
    for name, count in [('tests-reviewed.txt', 40), ('tests-final.txt', 42)]:
        log = (P / 'preflight-015a' / name).read_text()
        assert f'Ran {count} tests' in log and log.rstrip().endswith('OK')
    assert 'FAILED (failures=3, errors=1)' in (P / 'preflight-015a/tests-initial.txt').read_text()
    data = outputs[P / 'preflight-015a/double.stdout.json']
    for mode in ['dqn', 'double']:
        assert [r['seed'] for r in data['comparisons'][mode] if r['policy'] == [1, 1, 1, 1]] == [0, 5, 6, 7]
        assert abs(data['mean_returns'][mode] - .4645) < 1e-14
    assert data['unequal_means']['exact_averages'] == ['7/8', '3/8', '7/8']
    coverage = json.loads((R / 'docs/coverage.json').read_text())['actual']
    assert coverage['bilingualTopics'] == 700 and coverage['articles'] == 1400
    assert len(sources) == 6 and sum(x['formulas'] for x in settings.values()) == 25
    for path in outputs:
        assert not path.exists()
    for path, data in outputs.items():
        with path.open('x') as f:
            json.dump(data, f, indent=2, allow_nan=False)
            f.write('\n')
    paths = {Path(__file__), R / 'src/data/catalogue.txt', R / 'src/data/sources.ts', R / 'requirements-examples.txt'}
    paths.update(R / 'scripts' / name for name in ['build-dqn-extension-prototypes.py',
        'configure-dqn-extension-drafts.py', 'refine-dqn-extension-numerics.py', 'guard-replay-priority-overflow.py'])
    paths.update(P / name for name in ['settings-015a.json', 'source-evidence-015a.md',
        'prototype-review-015a.md', 'viewed-source-pages-015a.json'])
    for folder in ['preflight-015a', 'program-templates-015a', 'research-inputs-015a', 'prototype-revisions-015a']:
        paths.update(p for p in (P / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    report = dict(status='preflight-passed', date='2026-09-23', baseline=BASE,
                  reviewer='single AI author self-check', python=platform.python_version(), numpy=np.__version__,
                  prototypeTests=42, originalPrograms=4, topicContracts=4, plannedFormulaPairs=25,
                  newSourceCandidates=6, newPublishedTopics=0, newPublishedArticles=0,
                  scope='Scoped readings, exact toy arithmetic and executed prototypes only. Equal eight-seed mean returns for DQN and Double DQN retained; no manuscript, figure, Atari replication or publication claim.',
                  files={str(p.relative_to(R)): sha(p) for p in sorted(paths)})
    with target.open('x') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('015a preflight bound:4 programs,42 tests,6 scoped sources; production700/1400 unchanged.')


if __name__ == '__main__':
    main()
