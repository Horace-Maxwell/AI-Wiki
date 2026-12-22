#!/usr/bin/env python3
"""Check picture packages: python3 scripts/check-picture.py [--reword] <topic> [<topic> ...]

Runs each topic's scenes.py and tries its placement without changing the articles.
Prints every problem, then READY or NOT READY per topic. With --reword the pictures are already in the
articles and only their words change: the placement is not tried, and the plain-words rules apply to all.
"""
import json, os, re, subprocess, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
PY = str(R / '.venv' / 'bin' / 'python3')
ENV = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
YELLOW = '#ffd866'
NUMBER = re.compile(r'\d+(?:[.,/]\d+)*')
CODE = re.compile(r'`[^`]+`|\b\w+=(?:True|False|None|\d\w*)|\b[a-z]+(?:_[a-z]+)+\b|\b[a-z_]+\(\)|\b[a-z]+\.[a-z_]+\(')

REWORD = '--reword' in sys.argv


def check(topic):
    bad = []
    pkg = R / 'editorial' / 'visual-pass' / topic
    try:
        place = json.loads((pkg / 'placement.json').read_text())
        source = (pkg / 'scenes.py').read_text()
    except Exception as e:
        return [f'cannot read the package: {e}']
    if not 1 <= len(place) <= 3:
        bad.append('placement.json must list 1 to 3 scenes')
    if re.search(r'except (ImportError|ModuleNotFoundError|Exception)|except:', source):
        bad.append('scenes.py must fail loudly: remove the try/except fallback')
    if not REWORD:
        run = subprocess.run([PY, str(R / 'scripts' / 'apply-visual-pass.py'), topic, '--dry-run'], capture_output=True, text=True, cwd=R, env=ENV)
        bad += [x for x in run.stderr.splitlines() if x.strip()] if run.returncode else []
    own = subprocess.run([PY, str(pkg / 'scenes.py')], capture_output=True, text=True, cwd=R, env=ENV)
    bad += [x for x in own.stderr.splitlines() if x.startswith(('LAYOUT', 'NUMBER'))]
    if own.returncode:
        return bad or own.stderr.splitlines()[-3:]
    for p in place:
        data = json.loads((R / 'public' / 'anim' / topic / f'{p["name"]}.json').read_text())
        n = len(data['steps'])
        if not 4 <= n <= 8:
            bad.append(f'{p["name"]}: {n} steps; use 4 to 8')
        for e in data['els']:
            if e['t'] == 'text' and e['a']['y'] < 0.75 * float(e['a'].get('font-size', 14)):
                bad.append(f'{p["name"]}: the top of text {e["id"]} is cut off; move it (for an axis label, start the axes lower)')
        plain = REWORD or not (pkg / 'intuition-en.md').exists()   # older packages follow the older brief
        long_en, long_zh = (140, 70) if plain else (190, 95)
        if plain and (len(data['title']['en']) > 48 or len(data['title']['zh']) > 22):
            bad.append(f'{p["name"]}: title too long ({len(data["title"]["en"])} en, {len(data["title"]["zh"])} zh); at most 48 and 22')
        for i, st in enumerate(data['steps'], 1):
            cap = st['cap']
            if len(cap['en']) > long_en or len(cap['zh']) > long_zh:
                bad.append(f'{p["name"]} step {i}: caption too long ({len(cap["en"])} en, {len(cap["zh"])} zh); at most {long_en} and {long_zh}')
            for lang in ('en', 'zh') if plain else ():
                if len(NUMBER.findall(cap[lang])) > 4:
                    bad.append(f'{p["name"]} step {i} [{lang}]: more than four numbers in the caption')
                for x in CODE.findall(cap[lang]):
                    bad.append(f'{p["name"]} step {i} [{lang}]: code in the caption: {x}')
            if not st.get('set'):
                bad.append(f'{p["name"]} step {i}: nothing changes on the stage')
            elif i < n and YELLOW not in json.dumps(st['set']).lower():
                bad.append(f'{p["name"]} step {i}: nothing turns yellow; highlight what the caption names')
        if plain and p.get('caption'):
            cap = p['caption']
            if len(cap['en']) > 180 or len(cap['zh']) > 90:
                bad.append(f'{p["name"]}: figure caption too long ({len(cap["en"])} en, {len(cap["zh"])} zh); at most 180 and 90')
            for lang in ('en', 'zh'):
                if len(NUMBER.findall(cap[lang])) > 4 or CODE.search(cap[lang]):
                    bad.append(f'{p["name"]}: figure caption in {lang} has code or more than four numbers; say the lesson in plain words')
        bad += [f'{p["name"]}: {x}' for x in seen(data)]
        for key in ('alt', 'caption'):
            for lang in ('en', 'zh'):
                if not p.get(key, {}).get(lang, '').strip():
                    bad.append(f'{p["name"]}: no {key} in {lang}')
    return bad


def light(rgb):
    r = [x / 255 for x in rgb]
    r = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in r]
    return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]


def now_boxes(now, kind):
    return [a for k, a in now.items() if kind[k] == 'rect' and a.get('o', 1) > 0.3 and a.get('stroke', 'none') != 'none'
            and float(a['width']) > 40 and float(a['height']) > 14]


def seen(data):
    """Parts that are given a colour or a text but never made visible, and words that vanish on a filled box."""
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    plain = lambda a: str(a.get('fill', '')).startswith('#') and len(a['fill']) == 7
    now = {e['id']: dict(e['a']) for e in data['els']}
    kind = {e['id']: e['t'] for e in data['els']}
    shown = {k for k, a in now.items() if a.get('o', 1) > 0}
    meant, out = {}, []
    for i, st in enumerate(data['steps'], 1):
        for k, v in st['set'].items():
            now[k].update(v)
            if now[k].get('o', 1) > 0:
                shown.add(k)
            elif 'o' not in v:
                meant.setdefault(k, i)
        below = []
        for k, a in now.items():
            if kind[k] == 'rect' and plain(a):
                below.append(a)
            if kind[k] != 'text' or a.get('o', 1) < 0.5 or not plain(a) or a['fill'] == '#3a4866':   # that grey is "switched off"
                continue
            t = a.get('text')
            t = t['en'] if isinstance(t, dict) else str(t)
            w = len(t) * float(a.get('font-size', 12)) * 0.55
            x = a['x'] + a.get('tx', 0) - {'middle': w / 2, 'end': w}.get(a.get('text-anchor'), 0)
            y = a['y'] + a.get('ty', 0) - 4
            back = rgb(data['bg'])
            top, foot = y + 4 - 0.76 * float(a.get('font-size', 12)), y + 4 + 0.2 * float(a.get('font-size', 12))
            for b in now_boxes(now, kind):
                bx, by = b['x'] + b.get('tx', 0), b['y'] + b.get('ty', 0)
                if x > bx - 2 and x + w < bx + b['width'] + 2 and (
                        any(top + 2.5 < edge < foot - 2.5 for edge in (by, by + b['height']))
                        or y + 1 > by + b['height'] and top < by + b['height'] + 0.5 or y + 4 < by < y + 5.5):
                    note = f'step {i}: text {k} ({t}) touches or crosses the border of a box; move one of them'
                    if not any(f'text {k} (' in o and 'border' in o for o in out):
                        out.append(note)
            for b in below:
                bx, by = b['x'] + b.get('tx', 0), b['y'] + b.get('ty', 0)
                if min(x + w, bx + b['width']) - max(x, bx) > 0.6 * w and by <= y <= by + b['height']:
                    al = b.get('o', 1) * float(b.get('fill-opacity', 1))
                    back = [p * al + q * (1 - al) for p, q in zip(rgb(b['fill']), back)]
            lo, hi = sorted((light(rgb(a['fill'])), light(back)))
            if t.strip() and (hi + 0.05) / (lo + 0.05) < 2.2:
                out.append(f'step {i}: text {k} ("{t[:20]}") cannot be read on the box behind it; put it beside the box or make it dark')
    out += [f'step {i}: {k} is changed but never made visible; add "o": 1 in the step where it should appear' for k, i in meant.items() if k not in shown]
    return out


failed = 0
for topic in [a for a in sys.argv[1:] if a != '--reword']:
    problems = list(dict.fromkeys(check(topic)))
    for x in problems:
        print(f'{topic}: {x}')
    print(f'{topic}: {"NOT READY" if problems else "READY"}')
    failed += bool(problems)
sys.exit(failed > 0)
