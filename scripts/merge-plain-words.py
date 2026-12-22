"""Collect the finished "In plain words" files into src/data/plain-words.json: python3 scripts/merge-plain-words.py"""
import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
merged = {}
skipped = []
for path in sorted((ROOT / 'editorial/plain-words/out').glob('job-*.json')):
    if subprocess.run([sys.executable, ROOT / 'scripts/check-plain-words.py', path], capture_output=True).returncode:
        skipped.append(path.stem)
        continue
    merged |= json.loads(path.read_text())
# One style for the meanings: no full stop, no capital on an ordinary first word.
ORDINARY = set('''A An The When How Whether Out Shared Hidden Items Total Wide Gradually Internal Adjusted
    Ordinary Two Systems Automated Emissions'''.split())
for entry in merged.values():
    for lang in ('en', 'zh'):
        for word in entry[lang]['words']:
            text = word['means'].strip().rstrip('.。')
            first = text.split(' ')[0]
            if lang == 'en' and (first in ORDINARY or first.isalpha() and first.istitle() and first.endswith('ing')):
                text = text[0].lower() + text[1:]
            word['means'] = text
rows = ',\n'.join(f'{json.dumps(k)}:{json.dumps(merged[k], ensure_ascii=False, separators=(",", ":"))}' for k in sorted(merged))
(ROOT / 'src/data/plain-words.json').write_text('{\n' + rows + '\n}\n')
print(f'{len(merged)} topics; left out: {", ".join(skipped) or "none"}')
