#!/usr/bin/env python3
"""Collect the checked paper guides in editorial/papers/out into src/data/papers.json.

Usage: python3 scripts/merge-paper-guides.py
Papers without a guide, and guides in which check-paper-guides.py finds a problem, are left out and listed.
"""
import json, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
P = R / 'editorial' / 'papers'
files = [P / 'out' / 'example.json', *sorted((P / 'out').glob('job-*.json'))]
check = subprocess.run([sys.executable, 'scripts/check-paper-guides.py', *map(str, files)], cwd=R, capture_output=True, text=True)
if check.stderr:
    sys.exit(check.stderr)
faulty = {line.split(' ', 1)[1].split(':')[0] for line in check.stdout.splitlines() if ': ' in line}
guides = {}
for f in files:
    guides.update(json.loads(f.read_text()))
out, missing = [], []
for paper in json.loads((P / 'list.json').read_text()):
    g = guides.get(paper['id'])
    if not g or paper['id'] in faulty:
        missing.append(paper['id'])
        continue
    out.append({
        **{k: paper[k] for k in ('id', 'theme', 'year', 'source', 'url', 'topics')},
        'title': g['title'], 'venue': g['venue'], 'lesson': g['lesson'],
        # The page number is only useful when the reader opens the same file that was checked.
        'where': [{'at': p['where'], **({} if 'text' in paper else {'page': p['page']})} for p in g['proof']],
        'en': g['en'], 'zh': g['zh'],
    })
(R / 'src' / 'data' / 'papers.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
print(f'{len(out)} guides; {len(missing)} left out: {", ".join(missing[:12])}{" …" if len(missing) > 12 else ""}')
