"""Assemble three new standalone 014j prototypes; refuse every overwrite."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / 'editorial/pending-014'
T = P / 'program-templates-014j'
OUT = P / 'preflight-014j'
footer = "\n\nif __name__ == '__main__':\n    import json\n    print(json.dumps(demo(), indent=2, allow_nan=False))\n"
payload = {}
for name in ['dqn', 'replay', 'target']:
    common = (T / 'network.py').read_text() if name != 'replay' else ''
    payload[OUT / (name + '.py')] = common + (T / (name + '.py')).read_text() + footer
assert not any(p.exists() for p in payload), 'Preserve existing prototypes and corrections'
OUT.mkdir(exist_ok=True)
for path, text in payload.items():
    with path.open('x') as f:
        f.write(text)
print('Three standalone original prototypes assembled; not published.')
