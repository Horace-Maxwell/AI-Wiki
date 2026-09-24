"""Preserve initial 015a prototypes, then tighten numeric domains and tree updates."""
from pathlib import Path
import json
import shutil

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
A = P / 'prototype-revisions-015a/numeric-domains'
assert not A.exists()
A.mkdir(parents=True)
for name in ['prioritized', 'categorical']:
    for folder, suffix in [('program-templates-015a', '.py'), ('preflight-015a', '.py'), ('preflight-015a', '.stdout.txt')]:
        src = P / folder / (name + suffix)
        dst = A / folder / src.name
        dst.parent.mkdir(exist_ok=True)
        shutil.copy2(src, dst)
edits = {
    'prioritized': [
        ('''        leaves = self.nodes[self.base:self.base + self.capacity].copy()
        for i, v in replacements.items():
            leaves[i] = v
        if not math.isfinite(math.fsum(leaves)):
            raise ValueError('Finite total required')
        for i, v in replacements.items():
            j = self.base + i
            self.nodes[j] = v
            while j > 1:
                j //= 2
                self.nodes[j] = self.nodes[2 * j] + self.nodes[2 * j + 1]
''', '''        # Validate the final affected paths before committing any mutation.
        pending = {self.base + i: v for i, v in replacements.items()}
        frontier = set(pending)
        while frontier and frontier != {1}:
            parents = {j // 2 for j in frontier if j > 1}
            for j in parents:
                value = pending.get(2 * j, self.nodes[2 * j]) + pending.get(2 * j + 1, self.nodes[2 * j + 1])
                if not math.isfinite(value):
                    raise ValueError('Finite tree sums required')
                pending[j] = value
            frontier = parents
        for j, value in pending.items():
            self.nodes[j] = value
'''),
        ('''        return [self.tree.nodes[self.tree.base + i] / self.tree.total for i in range(self.size)]
''', '''        ps = [self.tree.nodes[self.tree.base + i] / self.tree.total for i in range(self.size)]
        if any(p <= 0 or not math.isfinite(p) for p in ps):
            raise ValueError('Probability dynamic range is not representable')
        return ps
'''),
        ('''        raw = [(self.size * p) ** (-beta) for p in ps]
''', '''        try:
            raw = [(self.size * p) ** (-beta) for p in ps]
        except OverflowError as error:
            raise ValueError('Importance weights are not representable') from error
        if not all(math.isfinite(w) for w in raw):
            raise ValueError('Importance weights are not representable')
'''),
    ],
    'categorical': [
        ('''    gaps = np.diff(z)
    if np.any(gaps <= 0) or not np.allclose(gaps, gaps[0], rtol=1e-12, atol=1e-12):
''', '''    with np.errstate(over='ignore', invalid='ignore'):
        gaps = np.diff(z)
    if not np.isfinite(gaps).all() or np.any(gaps <= 0) or not np.allclose(gaps, gaps[0], rtol=1e-12, atol=0):
'''),
        ('''    transformed = reward + (0. if terminated else gamma) * z
''', '''    with np.errstate(over='ignore', invalid='ignore'):
        transformed = reward + (0. if terminated else gamma) * z
    if not np.isfinite(transformed).all():
        raise ValueError('Transformed support is not representable')
'''),
        ('''    shifted = logits - logits.max()
''', '''    with np.errstate(over='ignore', invalid='ignore'):
        shifted = logits - logits.max()
    if not np.isfinite(shifted).all():
        raise ValueError('Logit differences are not representable')
'''),
    ],
}
for name, replacements in edits.items():
    for folder in ['program-templates-015a', 'preflight-015a']:
        path = P / folder / (name + '.py')
        text = path.read_text()
        for old, new in replacements:
            assert text.count(old) == 1, (path, old)
            text = text.replace(old, new)
        path.write_text(text)
(A / 'reason.json').write_text(json.dumps(dict(
    initialTests='40 tests:3 failures and1 error, retained at preflight-015a/tests-initial.txt',
    changes=['Tree updates validate affected paths atomically, retaining logarithmic paths instead of scanning all leaves.',
             'Reject underflowed probabilities and unrepresentable importance weights.',
             'Use relative-only equal-spacing tolerance and reject overflowed support/logit differences.'],
    preserved='Initial templates, programs and demo outputs. Tests are unchanged; no relaxed assertions.'), indent=2) + '\n')
print('Initial versions retained; implementations tightened without changing tests.')
