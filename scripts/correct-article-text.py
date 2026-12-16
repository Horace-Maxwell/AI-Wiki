#!/usr/bin/env python3
"""Correct exact sentences in published articles and write the correction record.

Usage: python3 scripts/correct-article-text.py <record-name> <date> <corrections.json>

corrections.json: {topic: {"why": {en, zh}, "replace": {en: [[before, after], ...], zh: [...]}}}
Run from a clean commit. Every "before" must occur exactly once. Earlier checks stay as the audit record.
"""
import hashlib, json, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
PY = str(R / '.venv' / 'bin' / 'python3')
record, date, spec = sys.argv[1], sys.argv[2], json.loads(Path(sys.argv[3]).read_text())
run = lambda *a: subprocess.run(a, cwd=R, check=True, capture_output=True, text=True).stdout
out = R / 'editorial' / 'corrections' / record
if out.exists():
    sys.exit(f'{out} exists; choose a new record name')
if run('git', 'status', '--porcelain', '--untracked-files=no').strip():
    sys.exit('commit or undo the changes to tracked files first')
base = run('git', 'rev-parse', 'HEAD').strip()
path = R / 'src' / 'data' / 'reviews.json'
reviews = json.loads(path.read_text())
changed, notes = ['src/data/reviews.json'], []
new = {}
for topic, item in spec.items():
    for lang, pairs in item['replace'].items():
        f = f'src/content/articles/{lang}/{topic}.mdx'
        text = (R / f).read_text()
        for before, after in pairs:
            if text.count(before) != 1:
                sys.exit(f'{f}: {text.count(before)} matches for {before!r}')
            text = text.replace(before, after)
        new[f] = text
for f, text in new.items():
    (R / f).write_text(text)
    changed.append(f)
for topic, item in spec.items():
    entry = reviews[topic]
    entry['checks'].append({
        'zh': f'文字更正（{date}）：{item["why"]["zh"]}（AI 核查，非人工审稿）记录见 editorial/corrections/{record}。',
        'en': f'Text correction ({date}): {item["why"]["en"]} (An AI check, not human review.) Record: editorial/corrections/{record}.'})
    entry['files'] = {l: hashlib.sha256((R / f'src/content/articles/{l}/{topic}.mdx').read_bytes()).hexdigest() for l in ('en', 'zh')}
    notes.append(f'- **{topic}.** {item["why"]["en"]}')
path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
out.mkdir(parents=True)
(out / 'README.md').write_text(f'# Text corrections ({date})\n\n' + '\n'.join(notes) + '\n\n`exact.patch` holds the whole change; `preservation-report.json` confirms that every other file is unchanged.\n')
changed.sort()
(out / 'changed-files.txt').write_text('\n'.join(changed) + '\n')
(out / 'exact.patch').write_bytes(subprocess.run(['git', 'diff', '--no-ext-diff', base, '--', *changed], cwd=R, check=True, capture_output=True).stdout)
run(PY, 'scripts/verify-correction-preservation.py', '--base', base, *[f'--changed={f}' for f in changed],
    '--patch', str((out / 'exact.patch').relative_to(R)), '--report', str(out / 'preservation-report.json'))
run('git', 'add', str(out), *changed)
print(f'{len(spec)} topics corrected; record {out.relative_to(R)}')
