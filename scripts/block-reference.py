"""Recompute the arrays in the first run_block example on the two lesson pages.

No page code is executed. This independent calculation uses the same seed,
shapes, mask and stabilizer. Pass --write to refresh the frozen fixture.
"""
import json
import sys
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[1]
path = root / 'src/data/block-fixture.json'
for lang in ('en', 'zh'):
    page = (root / 'src/content/lessons' / lang / 'transformer-block.mdx').read_text()
    cell = page.split('<PythonCell', 1)[1].split('`', 2)[1]
    for text in (
        'std + 1e-5', 'np.random.default_rng(0)', 'scores = (Q @ K.T) / np.sqrt(4)',
        'np.triu(np.ones((n, n)), k=1)', 'x = x + (weights @ V)', 'mid = np.maximum(0, h2 @ W1)',
        'x = x + (mid @ W2)', '[1.0, 0.0, 2.0, 1.0]', '[0.0, 2.0, 1.0, 1.0]', '[2.0, 1.0, 0.0, 3.0]',
    ):
        if text not in cell:
            raise ValueError(f'{lang} block example changed near {text}')

rng = np.random.default_rng(0)
arrays = {key: rng.normal(0, 0.5, size) for key, size in (
    ('Wq', (4, 4)), ('Wk', (4, 4)), ('Wv', (4, 4)), ('W1', (4, 8)), ('W2', (8, 4))
)}
x = np.array([[1, 0, 2, 1], [0, 2, 1, 1], [2, 1, 0, 3]], dtype=float)

def norm(m):
    return (m - np.mean(m, axis=1, keepdims=True)) / (np.std(m, axis=1, keepdims=True) + 1e-5)

def run():
    h = norm(x)
    q, k, v = (h @ arrays[key] for key in ('Wq', 'Wk', 'Wv'))
    exp = np.tril(np.exp((q @ k.T) / 2))
    probs = exp / exp.sum(axis=1, keepdims=True)
    attn = probs @ v
    a = x + attn
    mid = np.maximum(norm(a) @ arrays['W1'], 0)
    ff = mid @ arrays['W2']
    return dict(x=x, h=h, q=q, k=k, v=v, probs=probs, attn=attn, a=a, mid=mid, ff=ff, out=a+ff)

values = {name: rows.tolist() for name, rows in {**arrays, **run()}.items()}
if '--write' in sys.argv:
    path.write_text(json.dumps(values, indent=2) + '\n')
existing = json.loads(path.read_text())
if existing.keys() != values.keys():
    raise ValueError('fixture fields changed')
for name, rows in values.items():
    np.testing.assert_allclose(existing[name], rows, rtol=1e-12, atol=1e-12)
print(f'NumPy {np.__version__} · {len(values)} verified tables, {sum(np.size(a) for a in values.values())} scalars')
