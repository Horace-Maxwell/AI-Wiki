"""Replay reviewed references on the local, versioned paper-text cache.

Runs from the project root. No downloads, no changes to extracts or records.
The two manually read PDF passages are transcription checks only. See
editorial/learning-studio/paper-reviews/source-pages.md for the exact scope.
"""
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import unicodedata


ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'editorial/learning-studio/paper-reviews'
CACHE = ROOT / '.paper-text'
NUM = re.compile(r'-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|(?<![\w.])-?\.\d+')


def need(condition, where):
    if not condition:
        raise ValueError(where)


def entries(name):
    sheet = json.loads((REVIEW / name).read_bytes())
    need(sheet['schema'] == 1 and sheet['status'] == 'ai-self-check', name)
    rows = {r['id']: r for r in sheet['items']}
    need(len(rows) == len(sheet['items']) == 148, name)
    return rows


def page_lines(record):
    paper = record['id']
    need(re.fullmatch('[a-z0-9-]+', paper), paper)
    raw = (CACHE / (paper + '.txt')).read_bytes()
    need(hashlib.sha256(raw).hexdigest() == record['textSHA256'], paper + ' changed extract')
    pieces = re.findall(r'^=== page (\d+) ===\n(.*?)(?=^=== page |\Z)', raw.decode(), re.S | re.M)
    pages = {}
    for page, contents in pieces:
        page = int(page)
        if page not in record['pages']:
            continue
        need(page not in pages, paper + ' repeated page')
        pages[page] = [
            unicodedata.normalize('NFKC', line).translate(str.maketrans('−–—﹣', '----'))
            .replace('\u200b', '').replace(' ,', ',')
            for line in contents.splitlines()
        ]
    need(sorted(pages) == record['pages'], paper + ' missing page')
    return pages


def observed(kind, rows, index, cell):
    page, line, field = cell
    need(line >= 1 and field >= 0, 'invalid coordinate')
    text = rows[page][line - 1]
    if kind == 'written':
        need(field == 0 and re.search(r'physical robot is three[.] In simulation we have run six', text),
             'parallel layers')
        return D([3, 6][index])
    if kind == 'wins':
        # Every row is one game. Names also appear in the two player columns.
        need(field == 0, 'game range')
        group = ['Informal', 'Formal'][index]
        games = [s for s in rows[page][line - 1:line + 9] if re.search(r'\b' + group + r'\b', s)]
        need(len(games) == 5, 'unexpected number of games')
        return D(sum(bool(re.search(r'AlphaGo\s+wins\b', s)) for s in games))
    need(field > 0, 'missing numeric field')
    if kind == 'scientific':
        return D(text.split()[field - 1])
    digits = NUM.findall(text)[field - 1].replace(',', '')
    if kind == 'slope':
        # The historical scan loses the decimal mark and emits separate minus glyphs.
        return D('0.' + digits).quantize(D('0.0001'), rounding=ROUND_HALF_UP)
    value = D(digits)
    if kind == 'printed':
        return value
    if kind == 'hundredth':
        return value / 100
    if kind == 'minutes':
        need(('hours' if index < 3 else 'minutes') in text, 'unexpected time unit')
        return value * 60 if index < 3 else value
    if kind == 'percent':
        return value * 100
    raise ValueError(kind)


def main():
    pages = entries('chart-pages.json')
    cells = entries('chart-cells.json')
    need(set(pages) == set(cells), 'coverage')
    methods = Counter()
    for paper, chart in cells.items():
        location = pages[paper]
        need(location['source'] == chart['source'], paper + ' changed edition')
        kind = chart['check']
        expected = [D(str(x)) for x in chart['values']]
        if 'observations' in chart:
            need(kind in ('pdf', 'visual') and 'textSHA256' not in location and chart.get('locator'), paper)
            actual = [D(x) for x in chart['observations']]
        else:
            lines = page_lines(location)
            need({n for n, _, _ in chart['cells']} == set(lines), paper + ' unused page')
            actual = [observed(kind, lines, i, cell) for i, cell in enumerate(chart['cells'])]
        need(actual == expected, f'{paper} expected {expected}, found {actual}')
        methods[kind] += len(actual)
    transcription = methods['visual'] + methods['pdf']
    need(sum(methods.values()) == 519 and transcription == 5, 'value coverage')
    print('Chart checks', dict(methods))
    print('514 values from 146 archived extracts, 5 checked against transcriptions in 2 PDF readings')


if __name__ == '__main__':
    main()
