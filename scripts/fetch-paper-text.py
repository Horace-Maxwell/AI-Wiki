#!/usr/bin/env python3
"""Keep a local text copy of each paper that has a guide, so a guide can be checked against the paper itself.

Usage: python3 scripts/fetch-paper-text.py [<paper id> ...]

Reads editorial/papers/list.json, writes .paper-text/<id>.txt (git-ignored; pages start with "=== page N ==="),
and keeps no PDF. arXiv gets one request every three seconds.
"""
import concurrent.futures as cf, json, re, subprocess, sys, tempfile, time, html
from pathlib import Path
from paper_pdf_text import pages_of_pdf, with_page_numbers
R = Path(__file__).resolve().parents[1]; OUT = R / '.paper-text'; OUT.mkdir(exist_ok=True)
papers = [p for p in json.loads((R / 'editorial/papers/list.json').read_text()) if len(sys.argv) < 2 or p['id'] in sys.argv[1:]]

def pdf_url(u):
    m = re.search(r'arxiv\.org/(?:abs|pdf|html)/([\w.\-/]+?)(?:\.pdf)?$', u)
    return f'https://arxiv.org/pdf/{m[1]}' if m else u

def get(p):
    f = OUT / (p['id'] + '.txt')
    if f.exists() and f.stat().st_size > 5000: return p['id'], 'have'
    u = pdf_url(p.get('text') or p['url'])
    with tempfile.TemporaryDirectory() as d:
        raw = Path(d) / 'paper'
        r = subprocess.run(['curl', '-sSL', '--fail', '--max-time', '90', '--retry', '2', '-A', 'Mozilla/5.0', '-o', str(raw), u], capture_output=True, text=True)
        if r.returncode: return p['id'], 'FAILED ' + r.stderr.strip()[-80:]
        if raw.read_bytes()[:1024].lstrip()[:4] == b'%PDF':
            try:
                t = with_page_numbers(pages_of_pdf(raw))
            except (OSError, ValueError, subprocess.CalledProcessError) as exc:
                return p['id'], f'FAILED PDF extraction ({exc})'
        else:
            t = raw.read_text(errors='replace'); t = re.sub(r'(?is)<(script|style|nav|header|footer).*?</\1>', ' ', t)
            t = '=== web page ===\n' + html.unescape(re.sub(r'\n\s*\n+', '\n', re.sub(r'<[^>]+>', ' ', t)))
    if len(t) < 5000: return p['id'], f'TOO SHORT ({len(t)} characters)'
    f.write_text(t); return p['id'], f'{len(t) // 1000}k'

def arxiv(ps):
    out = []
    for p in ps:
        t = time.time(); out.append(get(p)); print(*out[-1], flush=True)
        if out[-1][1] != 'have': time.sleep(max(0, 3 - (time.time() - t)))
    return out
ax = [p for p in papers if 'arxiv.org' in (p.get('text') or p['url'])]; rest = [p for p in papers if p not in ax]
with cf.ThreadPoolExecutor(5) as ex:
    job = ex.submit(arxiv, ax); done = []
    for r in ex.map(get, rest): done.append(r); print(*r, flush=True)
    done += job.result()
bad = [r for r in done if r[1].startswith(('FAILED', 'TOO'))]
print(f'{len(done) - len(bad)} of {len(done)} papers have text'); [print(' ', *r) for r in bad]
