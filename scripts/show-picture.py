#!/usr/bin/env python3
"""Print the words of picture packages for a checker: python3 scripts/show-picture.py <topic> [...]"""
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
for t in sys.argv[1:]:
    for p in json.loads((R / 'editorial/visual-pass' / t / 'placement.json').read_text()):
        d = json.loads((R / 'public/anim' / t / f'{p["name"]}.json').read_text())
        both = lambda x: f'{x["en"]} ‖ {x["zh"]}' if isinstance(x, dict) and x.get('en') != x.get('zh') else (x['en'] if isinstance(x, dict) else str(x))
        print(f'\n=== {t} / {p["name"]}\nTITLE {both(d["title"])}')
        text = {e['id']: (e.get('text') or e.get('a', {}).get('text')) for e in d['els'] if e.get('text') or e.get('a', {}).get('text')}
        print('LABELS', ' · '.join(f'{k}: {both(v)}' for k, v in text.items()))
        for i, s in enumerate(d['steps'], 1):
            on = [k for k, v in s['set'].items() if v.get('o') == 1]
            hot = [k for k, v in s['set'].items() if '#ffd866' in json.dumps(v).lower()]
            print(f'{i}. {both(s["cap"])}\n   appears: {", ".join(on[:14])} | yellow: {", ".join(hot[:10])}' + ''.join(f' | {k} → {both(v["text"])}' for k, v in s['set'].items() if v.get('text')))
        print('AFTER', p['after_heading'], '|', both(p.get('after_text', p.get('after_paragraph')))[:300])
        print('ALT', both(p['alt']), '\nCAPTION', both(p['caption']))
