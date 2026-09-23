"""Bind already executed 014j prototype checks and scoped readings to exact files."""
from pathlib import Path
import ast
import hashlib
import json
import platform
import subprocess
import numpy as np

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'
BASE = 'a36a97305bcce99f7b2d190e59ad0b05fc4df41d'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target = P / 'checkpoint-014j-preflight.json'
    assert not target.exists()
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == BASE
    settings = json.loads((P / 'settings-014j.json').read_text())
    catalogue = {line.split('|')[0] for line in (R / 'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
    existing = json.loads(subprocess.check_output(['node', '--import', 'tsx', '--input-type=module', '-e',
        "import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"], cwd=R, text=True))
    old_ids = {s['id'] for s in existing}
    sources = {}
    canonical_outputs = {}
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
        path = P / f'preflight-014j/{name}.py'
        ast.parse(path.read_text())
        common = (P / 'program-templates-014j/network.py').read_text() if name != 'replay' else ''
        footer = "\n\nif __name__ == '__main__':\n    import json\n    print(json.dumps(demo(), indent=2, allow_nan=False))\n"
        assert path.read_text() == common + (P / f'program-templates-014j/{name}.py').read_text() + footer
        data = json.loads((P / f'preflight-014j/{name}.stdout.txt').read_text())
        canonical_outputs[P / f'preflight-014j/{name}.stdout.json'] = data
    log = (P / 'preflight-014j/tests-initial.txt').read_text()
    assert 'Ran 30 tests' in log and log.rstrip().endswith('OK')
    # Record the observed failures to learn; do not silently count them as optimal.
    dqn = canonical_outputs[P / 'preflight-014j/dqn.stdout.json']
    assert [r['seed'] for r in dqn['runs'] if r['policy'] == [1, 1, 1, 1]] == [0, 5, 6, 7]
    assert all(r['updates'] == 2985 and r['target_copies'] == 74 for r in dqn['runs'])
    assert abs(dqn['mean_return'] - .4645) < 1e-14
    coverage = json.loads((R / 'docs/coverage.json').read_text())['actual']
    assert coverage['bilingualTopics'] == 697 and coverage['articles'] == 1394
    assert len(sources) == 5
    for path, data in canonical_outputs.items():
        assert not path.exists()
    for path, data in canonical_outputs.items():
        with path.open('x') as f:
            json.dump(data, f, indent=2, allow_nan=False)
            f.write('\n')
    paths = {Path(__file__), R / 'scripts/build-dqn-prototypes.py', R / 'scripts/configure-dqn-drafts.py',
             P / 'settings-014j.json', P / 'source-evidence-014j.md', P / 'prototype-review-014j.md',
             R / 'src/data/catalogue.txt', R / 'src/data/sources.ts', R / 'requirements-examples.txt'}
    for folder in ['preflight-014j', 'program-templates-014j', 'research-inputs-014j']:
        paths.update(p for p in (P / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    report = dict(status='preflight-passed', date='2026-09-23', baseline=BASE,
                  reviewer='single AI author self-check', python=platform.python_version(), numpy=np.__version__,
                  prototypeTests=30, originalPrograms=3, topicContracts=3, plannedFormulaPairs=18,
                  newSourceCandidates=5, newPublishedTopics=0, newPublishedArticles=0,
                  scope='Scoped original sources and executable prototypes only. Four of eight DQN seeds learned the optimal policy; no manuscript/MDX/figure/Atari replication or publication claim.',
                  files={str(p.relative_to(R)): sha(p) for p in sorted(paths)})
    with target.open('x') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('014j preflight bound:3 prototypes,30 tests,5 scoped sources; production697/1394 unchanged.')


if __name__ == '__main__':
    main()
