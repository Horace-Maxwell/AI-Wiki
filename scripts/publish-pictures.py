#!/usr/bin/env python3
"""Apply checked picture packages and write their correction record.

Usage: python3 scripts/publish-pictures.py <record-name> <date> <notes.md> <topic> [<topic> ...]

Run from a clean commit. Each topic must pass check-picture.py first. The articles change only by the
inserted figures (and a rewritten opening section where the package has one); the script proves it by
saving the exact patch and comparing every other file with the commit it started from.
"""
import subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
PY = str(R / '.venv' / 'bin' / 'python3')
record, date, notes, topics = sys.argv[1], sys.argv[2], Path(sys.argv[3]).read_text(), sys.argv[4:]
run = lambda *a: subprocess.run(a, cwd=R, check=True, capture_output=True, text=True).stdout
out = R / 'editorial' / 'corrections' / record
if out.exists():
    sys.exit(f'{out} exists; choose a new record name')
base = run('git', 'rev-parse', 'HEAD').strip()
if run('git', 'status', '--porcelain', '--untracked-files=no').strip():
    sys.exit('commit or undo the changes to tracked files first')
check = subprocess.run([PY, 'scripts/check-picture.py', *topics], cwd=R, capture_output=True, text=True)
if check.returncode:
    sys.exit('not ready:\n' + '\n'.join(x for x in check.stdout.splitlines() if not x.endswith(': READY')))
changed = ['src/data/reviews.json']
for t in topics:
    files = [f'src/content/articles/{lang}/{t}.mdx' for lang in ('en', 'zh')]
    before = {f: (R / f).read_text() for f in files}
    run(PY, 'scripts/apply-visual-pass.py', t)
    if not (R / 'editorial' / 'visual-pass' / t / 'intuition-en.md').exists():
        for f in files:   # nothing but whole figure blocks may be new
            import re
            rest = re.sub(r'\n\n<figure data-anim="/anim/' + re.escape(t) + r'/.*?</figure>', '', (R / f).read_text(), flags=re.S)
            if rest != before[f]:
                sys.exit(f'{f}: more than the figure changed')
    changed += files
run(PY, 'scripts/record-visual-pass.py', record, date, *topics)
out.mkdir(parents=True)
(out / 'README.md').write_text(notes)
changed.sort()
(out / 'changed-files.txt').write_text('\n'.join(changed) + '\n')
(out / 'exact.patch').write_bytes(subprocess.run(['git', 'diff', '--no-ext-diff', base, '--', *changed], cwd=R, check=True, capture_output=True).stdout)
run(PY, 'scripts/verify-correction-preservation.py', '--base', base, *[f'--changed={f}' for f in changed],
    '--patch', str((out / 'exact.patch').relative_to(R)), '--report', str(out / 'preservation-report.json'))
run('git', 'add', str(out), *changed, *[f'editorial/visual-pass/{t}' for t in topics], *[f'public/anim/{t}' for t in topics])
print(f'{len(topics)} topics staged; record {out.relative_to(R)}')
