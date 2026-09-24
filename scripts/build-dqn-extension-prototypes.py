"""Assemble four fresh 015a teaching programs; never overwrite prior evidence."""
from pathlib import Path
R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
T, O = P / 'program-templates-015a', P / 'preflight-015a'
footer = "\n\nif __name__ == '__main__':\n    import json\n    print(json.dumps(demo(), indent=2, allow_nan=False))\n"
outputs = {}
for name in ['double', 'dueling', 'prioritized', 'categorical']:
    common = (T / 'network.py').read_text() if name == 'double' else ''
    outputs[O / (name + '.py')] = common + (T / (name + '.py')).read_text() + footer
assert not any(p.exists() for p in outputs)
O.mkdir(exist_ok=True)
for path, text in outputs.items():
    with path.open('x') as f:
        f.write(text)
print('Four original standalone programs assembled; not published.')
