#!/usr/bin/env python3
"""Apply one topic's visual-pass package to the published articles.

Usage: python3 scripts/apply-visual-pass.py <topic> [--dry-run]

Reads editorial/visual-pass/<topic>/{figures.py, placement.json, intuition-en.md, intuition-zh.md}:
  1. runs figures.py, which writes public/figures/<topic>/<name>-{en,zh}[-mobile].svg;
  2. replaces the first section of each article with intuition-<lang>.md (heading must match);
  3. inserts each figure after the requested paragraph of the requested section.
Refuses to run if the topic already has data-figure blocks from this pass.
"""
import json, re, subprocess, sys
from html import escape
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from animkit import html_subscripts

R = Path(__file__).resolve().parents[1]
topic = sys.argv[1]
dry = '--dry-run' in sys.argv
pkg = R / 'editorial' / 'visual-pass' / topic


HEDGES = {   # words that limit a claim (synonyms grouped); a plainer rewrite must keep each group at least as often
    'en': [r'\bmay\b|\bmight\b|\bcan\b|\bcould\b', r'\boften\b|\busually\b|\btypically\b|\bgenerally\b|\bin general\b',
           r'\bsometimes\b', r'\bsufficiently\b|\benough\b', r'\bapproximately\b|\babout\b|\broughly\b', r'\bsome\b',
           r'\bnot always\b|\bnot necessarily\b', r'\bif\b|\bwhen\b|\bwhenever\b|\bprovided\b', r'\bunless\b',
           r'\bonly\b', r'\balmost\b', r'\blikely\b', r'\buseful\b'],
    'zh': ['可能|或许|也许', '往往|常常|通常|一般', '有时', '足够', '约|大约|左右', '等', '不一定|未必|不见得|不保证|不再保证',
           '若|如果|假如|要是|只要|当', '只有|仅', '几乎'],
}


def fail(msg):
    sys.exit(f'{topic}: {msg}')


# the article numbers come from the pinned project environment (.venv, numpy 1.26.4), single-threaded
import os
env = dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
ANIM = (pkg / 'scenes.py').exists()   # animated scenes (ANIMATION-STANDARD.md) replace static figures.py
place = json.loads((pkg / 'placement.json').read_text())
if place:   # an empty placement list means: rewrite the intuition section only, no scenes
    script = pkg / ('scenes.py' if ANIM else 'figures.py')
    out = subprocess.run([str(R / '.venv' / 'bin' / 'python3'), str(script)], capture_output=True, text=True, cwd=R, env=env, timeout=600)
    if out.returncode:
        fail(f'{script.name} failed:\n' + out.stderr[-2000:])
    ANIM = ANIM or not (pkg / 'figures.py').exists()
figdir = R / 'public' / ('anim' if ANIM else 'figures') / topic


def dims(name, lang):
    svg = (figdir / f'{name}-{lang}.svg').read_text()
    w, h = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()
    return int(float(w)), int(float(h))


HEAD = re.compile(r'^(<h2 id="([^"]+)">.*</h2>|## .+)$', re.M)


def head_id(m):
    if m.group(2):
        return m.group(2)
    t = m.group(1)[3:].strip()
    e = re.search(r'\{#([^}]+)\}', t)
    return e.group(1) if e else re.sub(r'[^\w一-鿿]+', '-', t.lower()).strip('-')


def blocks(text):
    """Split a section body into top-level blocks, keeping code fences, lists, tables, html and math whole."""
    lines = text.split('\n')
    out, cur, fence, html = [], [], False, 0
    for ln in lines:
        s = ln.strip()
        if s.startswith('```') or s == '$$' or (s.startswith('$$') and not (len(s) > 2 and s.endswith('$$'))):
            fence = not fence
        if not fence and html == 0 and s == '':
            if cur:
                out.append('\n'.join(cur)); cur = []
            continue
        cur.append(ln)
        if not fence:
            html += len(re.findall(r'<(figure|details|div|table|picture)\b', ln)) - len(re.findall(r'</(figure|details|div|table|picture)>', ln))
    if cur:
        out.append('\n'.join(cur))
    return out


def is_para(b):
    s = b.lstrip()
    if re.match(r'<(?!(strong|em|a|code|b|i|span|sup|sub)\b)', s):
        return False   # block-level html or a component
    return not (s.startswith(('```', '$$', '|', '- ', '* ', '>', '#')) or re.match(r'\d+\. ', s))


for lang in ('en', 'zh'):
    f = R / 'src' / 'content' / 'articles' / lang / f'{topic}.mdx'
    src = f.read_text()
    if 'data-figure="' in src or 'data-anim="' in src:
        fail(f'{lang} already has visual-pass figures')
    fm_end = src.index('\n---', 3) + 4
    fm, body = src[:fm_end], src[fm_end:]
    heads = list(HEAD.finditer(body))
    if len(heads) < 2:
        fail(f'{lang}: fewer than two sections')
    if (pkg / f'intuition-{lang}.md').exists():   # a picture-only package leaves the opening section alone
        new_intro = (pkg / f'intuition-{lang}.md').read_text().strip('\n')
        if new_intro.split('\n', 1)[0].strip() != heads[0].group(1).strip():
            fail(f'{lang}: intuition heading changed:\n  {new_intro.splitlines()[0]}\n  {heads[0].group(1)}')
        old_intro = body[heads[0].start():heads[1].start()]
        lost = [c for c in re.findall(r'<([A-Z]\w+)', old_intro) if f'<{c}' not in new_intro]
        if lost:
            fail(f'{lang}: the rewrite drops components from the original intuition section: {lost}; keep them')
        for w in HEDGES[lang]:   # warn when a hedge group appears fewer times than in the original
            n_old, n_new = len(re.findall(w, old_intro, re.I)), len(re.findall(w, new_intro, re.I))
            if n_new < n_old:
                print(f'HEDGE {topic} [{lang}]: "{w}" appears {n_old}x in the original, {n_new}x in the rewrite', file=sys.stderr)
        body = body[:heads[0].start()] + new_intro + '\n\n' + body[heads[1].start():]
    for p in place:
        heads = list(HEAD.finditer(body))
        idx = [i for i, m in enumerate(heads) if head_id(m) == p['after_heading']]
        if not idx:
            fail(f'{lang}: no section {p["after_heading"]}')
        i = idx[0]
        start = heads[i].end()
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        sec = body[start:end]
        bl = blocks(sec)
        n, k = 0, None
        if 'after_text' in p:   # insert after the paragraph containing this exact snippet
            hits = [j for j, b in enumerate(bl) if p['after_text'][lang] in b]
            if len(hits) != 1 or not (is_para(bl[hits[0]]) or bl[hits[0]].strip().startswith('$$') or bl[hits[0]].strip().startswith('```')):   # a display equation or a whole code block is a fine anchor too (after the code, never between its lead-in and the code)
                fail(f'{lang}: after_text must match exactly one paragraph in {p["after_heading"]}: {p["after_text"][lang]!r} ({len(hits)} hits)')
            k = hits[0]
        else:
            for j, b in enumerate(bl):
                if is_para(b):
                    n += 1
                    if n == p['after_paragraph']:
                        k = j; break
        if k is None:
            fail(f'{lang}: section {p["after_heading"]} has fewer than {p["after_paragraph"]} paragraphs')
        anchor = bl[k]
        pos = start + sec.index(anchor) + len(anchor)
        w, h = dims(p['name'], lang)
        if ANIM:
            fig = (f'\n\n<figure data-anim="/anim/{topic}/{p["name"]}.json" data-lang="{lang}">\n'
                   f'  <img src="/anim/{topic}/{p["name"]}-{lang}.svg" alt="{escape(p["alt"][lang], quote=True)}" width="{w}" height="{h}" loading="lazy" />\n'
                   f'  <figcaption>{html_subscripts(escape(p["caption"][lang], quote=False))}</figcaption>\n</figure>')
            body = body[:pos] + fig + body[pos:]
            continue
        s = f'/figures/{topic}/{p["name"]}-{lang}'
        fig = (f'\n\n<figure data-figure="{topic}/{p["name"]}">\n  <picture>\n'
               f'    <source media="(max-width: 600px)" srcSet="{s}-mobile.svg" />\n'
               f'    <img src="{s}.svg" alt="{escape(p["alt"][lang], quote=True)}" width="{w}" height="{h}" loading="lazy" />\n'
               f'  </picture>\n  <figcaption>{html_subscripts(escape(p["caption"][lang], quote=False))}</figcaption>\n</figure>')
        body = body[:pos] + fig + body[pos:]
    if dry:
        print(f'--- {lang}: {len(src)} -> {len(fm) + len(body)} bytes')
    else:
        f.write_text(fm + body)
print(f'{topic}: applied {len(place)} figures' + (' (dry run)' if dry else ''))
