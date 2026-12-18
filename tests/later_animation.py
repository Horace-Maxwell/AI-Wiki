"""Frozen article tests and the stepped animations added after they froze.

Record: editorial/corrections/2026-12-18-frozen-tests-later-animations. From 2026-12-18 an article that
already had a still picture can gain one stepped animation: a whole `<figure data-anim="/anim/<topic>/...">`
block, inserted by scripts/publish-pictures.py, which proves that nothing else in the article changed.
The frozen tests of those articles were edited once, by EDITS below, so that

- `read(locale)` gives the article without those whole animation blocks, which must still equal the frozen copy;
- the review binding hashes `full(locale)`, the article as served;
- a check of an earlier correction's hashes reads `frozen_bytes(file, TOPIC)`: the article without those blocks,
  or the test file in its frozen form;
- a test that reads its own file reads `frozen_form(__file__)`: the file with EDITS undone, after checking
  that redoing EDITS gives the file back exactly. Every earlier self-check therefore still holds unchanged.
"""
import re
from pathlib import Path

IMPORT = 'import later_animation\n'
EDITS = [
    ("def read(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()",
     "def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()\n"
     "def read(locale):return later_animation.strip(full(locale),TOPIC)"),
    ("review['files'][locale],hashlib.sha256(read(locale).encode())",
     "review['files'][locale],hashlib.sha256(full(locale).encode())"),
    ("review['files'][lang],hashlib.sha256(read(lang).encode())",
     "review['files'][lang],hashlib.sha256(full(lang).encode())"),
    ("self.assertEqual(hashlib.sha256(file.read_bytes()).hexdigest(),correction['files']",
     "self.assertEqual(hashlib.sha256(later_animation.frozen_bytes(file,TOPIC)).hexdigest(),correction['files']"),
    ('Path(__file__).read_bytes()', 'later_animation.frozen_form(__file__).encode()'),
    ('Path(__file__).read_text()', 'later_animation.frozen_form(__file__)'),
]


def strip(text, topic):
    """The article without whole stepped-animation figures for this topic."""
    figure = r'\n\n<figure data-anim="/anim/' + re.escape(topic) + r'/[a-z0-9-]+\.json" data-lang="(?:en|zh)">\n.*?\n</figure>'
    return re.sub(figure, '', text, flags=re.S)


def edit(text):
    """The one recorded edit, applied to a frozen test file."""
    if IMPORT in text or any(new in text for _, new in EDITS):
        raise ValueError('already edited')
    first, rest = text.split('\n', 1)  # the module docstring stays first
    lines = rest.split('\n')
    at = next(i for i, line in enumerate(lines) if re.match(r'import [^\n]*\bre\b', line)) + 1
    text = first + '\n' + '\n'.join(lines[:at]) + '\n' + IMPORT + '\n'.join(lines[at:])
    for i, (old, new) in enumerate(EDITS):
        if i == 0 and text.count(old) != 1:
            raise ValueError(f'expected exactly one {old!r}')
        text = text.replace(old, new)
    return text


def unedit(text):
    for old, new in EDITS:  # the .encode() form before the plain one
        text = text.replace(new, old)
    if text.count(IMPORT) != 1:
        raise AssertionError('later_animation import missing')
    return text.replace(IMPORT, '', 1)


def frozen_form(path):
    current = Path(path).read_text()
    original = unedit(current)
    if edit(original) != current:
        raise AssertionError(f'{path}: differs from its frozen form by more than the recorded edit')
    return original


def frozen_bytes(path, topic):
    path = Path(path)
    if path.suffix == '.py':
        return frozen_form(path).encode()
    return strip(path.read_text(), topic).encode()
