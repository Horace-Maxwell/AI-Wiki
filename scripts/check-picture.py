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
        for key in ('alt', 'caption'):
            for lang in ('en', 'zh'):
                if not p.get(key, {}).get(lang, '').strip():
                    bad.append(f'{p["name"]}: no {key} in {lang}')
    return bad


failed = 0
for topic in [a for a in sys.argv[1:] if a != '--reword']:
    problems = list(dict.fromkeys(check(topic)))
    for x in problems:
        print(f'{topic}: {x}')
    print(f'{topic}: {"NOT READY" if problems else "READY"}')
    failed += bool(problems)
sys.exit(failed > 0)
