"""Preserve the reviewed prototype, then reject overflowing raw priorities before alpha."""
from pathlib import Path
import json
import shutil

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
A = P / 'prototype-revisions-015a/raw-priority'
assert not A.exists()
A.mkdir()
for folder, name in [('program-templates-015a', 'prioritized.py'),
                     ('preflight-015a', 'prioritized.py'),
                     ('preflight-015a', 'test_prototypes.py')]:
    src = P / folder / name
    dst = A / folder / name
    dst.parent.mkdir(exist_ok=True)
    shutil.copy2(src, dst)
for folder in ['program-templates-015a', 'preflight-015a']:
    path = P / folder / 'prioritized.py'
    text = path.read_text()
    replacements = [
        ('        i = self.cursor\n', "        if not math.isfinite(priority):\n            raise ValueError('Finite raw priority required')\n        i = self.cursor\n"),
        ('            updates[i] = abs(error) + self.epsilon\n', "            priority = abs(error) + self.epsilon\n            if not math.isfinite(priority):\n                raise ValueError('Finite raw priority required')\n            updates[i] = priority\n")]
    for old, new in replacements:
        assert text.count(old) == 1
        text = text.replace(old, new)
    path.write_text(text)
test = P / 'preflight-015a/test_prototypes.py'
text = test.read_text()
anchor = 'class Prioritized(unittest.TestCase):\n'
assert text.count(anchor) == 1
extra = '''
    def test_raw_priority_overflow_rejected_before_alpha_zero(self):
        replay = prioritized.PrioritizedReplay(2, alpha=0., epsilon=1e308)
        replay.add('old', 0.)
        snapshot = (replay.rows.copy(), replay.raw.copy(), replay.tree.nodes.copy(), replay.size, replay.cursor)
        with self.assertRaises(ValueError):
            replay.add('new', 1e308)
        self.assertEqual((replay.rows, replay.raw, replay.tree.nodes, replay.size, replay.cursor), snapshot)

    def test_raw_priority_update_overflow_is_atomic(self):
        replay = prioritized.PrioritizedReplay(2, alpha=0., epsilon=1e308)
        replay.add('old', 0.)
        snapshot = (replay.raw.copy(), replay.tree.nodes.copy())
        with self.assertRaises(ValueError):
            replay.update_errors([0], [1e308])
        self.assertEqual((replay.raw, replay.tree.nodes), snapshot)

'''
test.write_text(text.replace(anchor, anchor + extra))
(A / 'reason.json').write_text(json.dumps(dict(
    finding='Finite abs(error) plus finite epsilon can overflow; alpha0 turns infinity**0 into1 and otherwise hides invalid raw state.',
    correction='Reject nonfinite raw priority before transforming or mutating; two atomicity regression tests added.',
    preserved='Prior reviewed program/template and all40 original tests; tests-reviewed.txt retains that earlier run.'), indent=2) + '\n')
print('Raw-priority guard and two regressions added; earlier evidence retained.')
