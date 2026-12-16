#!/usr/bin/env python3
"""Publish plainer words for pictures that are already in the articles, with their correction record.

Usage: python3 scripts/publish-rewordings.py <record-name> <date> <notes.md> <topic> [<topic> ...]

Run from a commit whose only uncommitted changes are the rewritten scenes.py and placement.json of these
topics. Each topic must pass `check-picture.py --reword`. In an article only the alt text, size and caption
of its own figures change; the script refuses anything else.
"""
import hashlib, json, re, subprocess, sys
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'scripts'))
from animkit import html_subscripts
PY = str(R / '.venv' / 'bin' / 'python3')
record, date, notes, topics = sys.argv[1], sys.argv[2], Path(sys.argv[3]).read_text(), sys.argv[4:]
run = lambda *a: subprocess.run(a, cwd=R, check=True, capture_output=True, text=True).stdout
out = R / 'editorial' / 'corrections' / record
if out.exists():
    sys.exit(f'{out} exists; choose a new record name')
base = run('git', 'rev-parse', 'HEAD').strip()
dirty = [x for x in run('git', 'diff', '--name-only', 'HEAD').split('\n') if x]
extra = [x for x in dirty if not (x.startswith(('editorial/visual-pass/', 'public/anim/')) and x.split('/')[2] in topics)]
if extra:
    sys.exit(f'other tracked files have changes: {extra[:5]}')
check = subprocess.run([PY, 'scripts/check-picture.py', '--reword', *topics], cwd=R, capture_output=True, text=True)
if check.returncode:
    sys.exit('not ready:\n' + check.stderr[-800:] + '\n'.join(x for x in check.stdout.splitlines() if not x.endswith(': READY')))
path = R / 'src' / 'data' / 'reviews.json'
reviews = json.loads(path.read_text())
changed = ['src/data/reviews.json']
for t in topics:
    place = json.loads((R / 'editorial' / 'visual-pass' / t / 'placement.json').read_text())
    for lang in ('en', 'zh'):
        f = R / f'src/content/articles/{lang}/{t}.mdx'
        text = f.read_text()
        if set(re.findall(r'<figure data-anim="/anim/[^/]+/([^"]+)\.json"', text)) != {p['name'] for p in place}:
            sys.exit(f'{t} [{lang}]: the scene names differ from the article')
        for p in place:
            svg = (R / f'public/anim/{t}/{p["name"]}-{lang}.svg').read_text()
            w, h = (int(float(x)) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
            fig = (f'<figure data-anim="/anim/{t}/{p["name"]}.json" data-lang="{lang}">\n'
                   f'  <img src="/anim/{t}/{p["name"]}-{lang}.svg" alt="{escape(p["alt"][lang], quote=True)}" width="{w}" height="{h}" loading="lazy" />\n'
                   f'  <figcaption>{html_subscripts(escape(p["caption"][lang], quote=False))}</figcaption>\n</figure>')
            text, n = re.subn(r'<figure data-anim="/anim/' + re.escape(f'{t}/{p["name"]}.json') + r'" data-lang="' + lang + r'">.*?</figure>', lambda _: fig, text, flags=re.S)
            if n != 1:
                sys.exit(f'{t} [{lang}]: found {n} figures for {p["name"]}')
        if text != f.read_text():
            f.write_text(text)
            changed.append(str(f.relative_to(R)))
    reviews[t]['checks'].append({
        'zh': (f'图示文字改写（{date}）：动画的标题、说明、标签与替代文字改得更浅显，正文、公式、代码与练习未改动。由 Gemini（经 Antigravity 应用）改写，'
               f'并由另一个 Claude 子代理对照文章独立核查（AI 核查，非人工审稿）。记录见 editorial/corrections/{record}。'),
        'en': (f'Picture wording revised ({date}): titles, captions, labels and alt text of the animations are plainer; text, formulas, code and exercises are unchanged. '
               f'Gemini (through the Antigravity app) rewrote the words and a separate Claude subagent checked them against the article (an AI check, not human review). '
               f'Record: editorial/corrections/{record}.')})
    reviews[t]['files'] = {l: hashlib.sha256((R / f'src/content/articles/{l}/{t}.mdx').read_bytes()).hexdigest() for l in ('en', 'zh')}
path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
run('git', 'add', *[f'editorial/visual-pass/{t}' for t in topics], *[f'public/anim/{t}' for t in topics])
changed += [x for x in run('git', 'diff', '--cached', '--name-only', base).split('\n') if x]
changed = sorted(set(changed))
out.mkdir(parents=True)
(out / 'README.md').write_text(notes)
(out / 'changed-files.txt').write_text('\n'.join(changed) + '\n')
(out / 'exact.patch').write_bytes(subprocess.run(['git', 'diff', '--no-ext-diff', base, '--', *changed], cwd=R, check=True, capture_output=True).stdout)
run(PY, 'scripts/verify-correction-preservation.py', '--base', base, *[f'--changed={f}' for f in changed],
    '--patch', str((out / 'exact.patch').relative_to(R)), '--report', str(out / 'preservation-report.json'))
run('git', 'add', str(out), *changed)
print(f'{len(topics)} topics staged; record {out.relative_to(R)}')
