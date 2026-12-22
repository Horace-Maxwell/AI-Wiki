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
rows = ',\n'.join(f'{json.dumps(k)}:{json.dumps(merged[k], ensure_ascii=False, separators=(",", ":"))}' for k in sorted(merged))
(ROOT / 'src/data/plain-words.json').write_text('{\n' + rows + '\n}\n')
print(f'{len(merged)} topics; left out: {", ".join(skipped) or "none"}')
