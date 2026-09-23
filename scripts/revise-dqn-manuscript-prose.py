"""Preserve first 014j drafts, then fix literal braces and English prose spacing.

Only exact body strings are substituted; code, display math, tags, reference IDs
and URLs are protected. This is a one-shot correction, not a broad MDX rewrite.
"""
from pathlib import Path
import difflib
import json
import re

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'
archive = P / 'draft-revisions-014j/literal-and-spacing'
assert not archive.exists()
settings = json.loads((P / 'settings-014j.json').read_text())
protected = re.compile(r'(\$\$.*?\$\$|`[^`]*`|<[^>]+>|https://\S+|\[[^\]]*\])', re.S)
words = set('Among IDs Lin Only Python Rewards The all among and are at capacity contain counts from insert is mean missing near not numbered pointer probability record records row seed size the through Action NumPy Once Seed Seeds about action always collects earning earns epsilon exactly for four has latest of per prediction return seeds state target v Tau Update copies error give likely or predicts sequence stays tau to update updates used uses value variance'.split())
changes = {}
for topic, spec in settings.items():
    folder = P / 'drafts-014j' / topic
    en = (folder / 'en.body').read_text()
    new = en
    parts = protected.split(new)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r'\b([A-Za-z]+)(?=\d)',
                          lambda m: m[0] + ' ' if m[0] in words else m[0], parts[i])
    new = ''.join(parts).replace('[Lin1992]', '[Lin 1992]')
    if topic == 'dqn':
        new = new.replace('State s∈{0,1,2,3} is encoded', 'State s is one of 0, 1, 2, 3 and is encoded')
    program = (P / f'preflight-014j/{spec["module"]}.py').read_text().rstrip()
    mdx = (folder / 'en.mdx').read_text()
    old_expanded = en.replace('@@PROGRAM@@', '```python\n' + program + '\n```')
    new_expanded = new.replace('@@PROGRAM@@', '```python\n' + program + '\n```')
    assert mdx.count(old_expanded) == 1
    changes[folder / 'en.body'] = new
    changes[folder / 'en.mdx'] = mdx.replace(old_expanded, new_expanded)
for name in ['zh.body.template', 'zh.body', 'zh.mdx']:
    path = P / 'drafts-014j/dqn' / name
    old = path.read_text()
    assert old.count('状态s∈{0,1,2,3}编码为') == 1
    changes[path] = old.replace('状态s∈{0,1,2,3}编码为', '状态s取0、1、2或3，编码为')
archive.mkdir(parents=True)
patch = []
for path, new in changes.items():
    old = path.read_text()
    assert old != new
    backup = archive / path.parent.name / path.name
    backup.parent.mkdir(exist_ok=True)
    with backup.open('x') as f:
        f.write(old)
    patch.extend(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                   fromfile=str(path.relative_to(R)), tofile=str(path.relative_to(R))))
    path.write_text(new)
(archive / 'revision.patch').write_text(''.join(patch))
(archive / 'reason.json').write_text(json.dumps(dict(
    reason='Literal MDX AST rejected naked set braces; initial English prose also lacked spaces before numeric values.',
    affectedFiles=[str(p.relative_to(R)) for p in changes],
    unchanged='All display equations, programs, metadata, source objects, numeric values and exercise answers.'), indent=2) + '\n')
print('Nine first-draft files retained; literal braces and English prose spacing revised.')
