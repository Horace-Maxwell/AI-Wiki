#!/usr/bin/env python3
"""Apply tests/later_animation.py's one recorded edit to every frozen article test that lacks it.

Usage: python3 scripts/edit-frozen-tests-for-animations.py

A frozen test is one that compares its article with a frozen copy (`FOLDER/f'{locale}.mdx'`). Frozen copies,
their sha256.json files and every other check stay as they were; see tests/later_animation.py.
"""
import hashlib, json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'tests'))
import later_animation

out = R / 'editorial' / 'corrections' / '2026-12-18-frozen-tests-later-animations'
manifest = out / 'manifest.json'
record = json.loads(manifest.read_text()) if manifest.exists() else {'files': {}}
done = 0
for path in sorted((R / 'tests').glob('test_*_ml_articles.py')):
    text = path.read_text()
    if not re.search(r"FOLDER/f'\{(locale|lang)\}\.mdx'", text) or 'import later_animation' in text:
        continue
    new = later_animation.edit(text)
    assert later_animation.unedit(new) == text
    path.write_text(new)
    record['files'][str(path.relative_to(R))] = {
        'before': hashlib.sha256(text.encode()).hexdigest(), 'after': hashlib.sha256(new.encode()).hexdigest()}
    done += 1
out.mkdir(parents=True, exist_ok=True)
manifest.write_text(json.dumps(record, indent=1, sort_keys=True) + '\n')
print(f'{done} frozen tests edited; {len(record["files"])} in the record')
