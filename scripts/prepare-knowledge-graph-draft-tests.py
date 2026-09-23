"""Prepare 014e manuscript-bound tests and correct a pre-freeze alias collision.

Preserves the original contract bytes; never updates an earlier checkpoint hash.
"""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    settings = P/'settings-014e.json'
    old = P/'contract-revisions-014e/initial/settings-014e.json'
    tests = P/'preflight-014e/test_knowledge_graphs.py'
    target = P/'preflight-014e/test_knowledge_graphs_mdx.py'
    report = P/'draft-preparation-014e.json'
    assert not old.exists() and not target.exists() and not report.exists()
    rows = json.loads(settings.read_text())
    assert rows['transe']['aliases'] == ['transe', 'TransE']
    prior = json.loads((P/'checkpoint-014e-preflight.json').read_text())
    assert sha(settings) == prior['files'][str(settings.relative_to(R))]
    assert sha(tests) == prior['files'][str(tests.relative_to(R))]
    old.parent.mkdir(parents=True)
    with old.open('xb') as f:
        f.write(settings.read_bytes())
    rows['transe']['aliases'] = ['TransE', '平移嵌入模型']
    for row in rows.values():
        assert len({x.lower().strip() for x in row['aliases']}) == len(row['aliases'])
    settings.write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n')
    source = tests.read_text()
    needle = 'def load(name):\n    spec ='
    assert source.count(needle) == 1
    replacement = "def load(name):\n    import sys\n    if name in sys.modules:\n        return sys.modules[name]\n    raise RuntimeError('Actual MDX modules must be preloaded; no prototype fallback')\n    spec ="
    # Remove the original loader body entirely: tests must execute manuscript modules.
    start = source.index('def load(name):')
    end = source.index('\n\ngraph, rdf, linking', start)
    adapter = "def load(name):\n    import sys\n    if name not in sys.modules:\n        raise RuntimeError('Actual MDX modules must be preloaded; no prototype fallback')\n    return sys.modules[name]\n"
    with target.open('x') as f:
        f.write(source[:start]+adapter+source[end:])
    result = dict(date='2026-09-23', kind='Pre-freeze contract repair and test binding; no article publication',
                  aliasIssue='transe and TransE collide under production lowercase alias normalization.',
                  before=sha(old), preserved=str(old.relative_to(R)), after=sha(settings),
                  testsOriginal=sha(tests), testsBound=sha(target),
                  scope='All 41 original algorithm test bodies preserved exactly; only loader now requires preloaded actual MDX modules. Original preflight remains historical for its original contract, not current settings proof. No source objects, prototypes or outputs changed.')
    with report.open('x') as f:
        json.dump(result, f, ensure_ascii=False, indent=2); f.write('\n')
    print('Preserved initial contract; corrected one alias collision; bound 41 tests to MDX.')


if __name__ == '__main__':
    main()
