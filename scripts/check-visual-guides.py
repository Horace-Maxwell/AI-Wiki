"""Compare static bilingual findings, citations and glossary targets to the checked guides.

Run after the static build. No requests go to publishers. An intact fragment
is distinct from a claim that every publisher's PDF viewer honors it.
"""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit


def text(value):
    return " ".join(value.split())


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = Counter()
        self.current = None
        self.claim = None
        self.term = None
        self.claims = {}
        self.citations = {}
        self.glossary = {}
        self.words = []
        self.stop = None
        self.capture = []
        self.plots = []
        self.models = []
        self.predictions = []
        self.claim_checks = []
        self.chart_links = []
        self.row_steps = []
        self.frames = []
        self.active_step = []
        self.studio_buttons = 0
        self.frame_links = []
        self.notebooks = []
        self.runs = []
        self.guesses = []
        self.inspections = []
        self.line_count = 0
        self.python = 0
        self.reviews = []
        self.copies = {}
        self.alternates = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'data-row-index' in a:
            assert 'hidden' not in a, (tag, 'expose rows before hydration')
            self.row_steps.append(int(a['data-row-index']))
        if tag == 'a' and 'data-chart-page' in a:
            assert a['target'] == '_blank' and 'noopener' in a['rel']
            self.chart_links.append((int(a['data-chart-page']), a['href']))
        name = a.get('id', '')
        if name:
            self.ids[name] += 1
        if tag == 'a' and 'data-paper-notebook' in a:
            self.notebooks.append((a.get('href'), a.get('download')))
        if tag == 'div' and 'trace-picture' in a.get('class', '').split() and a.get('data-shape'):
            self.active_step.append(a['data-frame'])
        elif 'data-frame' in a:
            assert tag == 'figure' and 'pair-frame' in a.get('class','').split()
            self.frames.append(a['data-frame'])
        if name == 'studio-steps':
            self.active_step.append(a['data-stage'])
        if tag == 'button' and a.get('aria-controls') == 'walk-explanation':
            self.studio_buttons += 1
        if 'data-frame-link' in a and tag == 'a':
            self.frame_links.append(a['href'])
        if 'data-supports' in a and name == 'claim-check':
            self.claim_checks.append(a['data-supports'])
        if 'data-prediction' in a:
            self.predictions.append((a['data-prediction'], a['data-result']))
        if 'data-run' in a and tag == 'a':
            self.runs.append((a['data-run'], a['href']))
        if 'data-guess' in a and tag == 'button':
            self.guesses.append(a['data-guess'])
        if 'data-inspect' in a and tag == 'a':
            self.inspections.append(a['href'])
        if a.get('data-plot'):
            self.plots.append(a['data-plot'])
        if 'data-shape' in a and 'trace-picture' in (a.get('class') or '').split():
            self.models.append(a['data-shape'])
        if 'data-equation-note' in a:
            self.line_count += 1
        if 'trace-program' in (a.get('class') or '').split():
            self.python += 1
        if 'proof-plot' in (a.get('class') or '').split():
            self.reviews.append(a['data-kind'])
        if 'data-evidence-step' in a:
            self.claim = int(a['data-evidence-step'])
            self.current = name
        if tag == 'a' and 'data-alternate' in a:
            self.alternates.append(a['href'])
        if self.claim is not None:
            if tag == 'p':
                self.start_text(tag)
            if tag == 'a' and a.get('target') == '_blank':
                if 'data-copy-edition' in a:
                    self.copies[self.claim] = a['href']
                elif 'data-original' in a:
                    self.citations[self.claim] = a['href']
        if tag == 'div' and re.fullmatch(r'term-\d+', name):
            self.term = name
            self.glyphs = []
        if self.term and tag in ('dt', 'dd'):
            self.start_text(tag)
        if tag == 'a' and 'data-term-link' in a:
            self.words.append((a.get('href'), int(a['data-term-link'])))

    def start_text(self, tag):
        self.stop = tag
        self.capture = []

    def handle_data(self, data):
        if self.stop:
            self.capture.append(data)

    def handle_endtag(self, tag):
        if tag == self.stop:
            value = text("".join(self.capture))
            if tag == 'p':
                self.claims[self.claim] = (self.current, value)
            if tag in ('dt', 'dd'):
                self.glyphs.append(value)
            self.stop = None
        if tag == 'div' and self.term:
            self.glossary[self.term] = tuple(self.glyphs)
            self.term = None
        if tag == 'li' and self.claim is not None:
            self.claim = self.current = None


def expected_source(url, entry):
    doc = urlsplit(url)
    pdf = url
    if doc.hostname == 'arxiv.org':
        pdf = re.sub(r"arxiv\.org/(abs|html)/", "arxiv.org/pdf/", url)
    if entry.get("page") and (pdf.endswith(".pdf") or "arxiv.org/pdf/" in pdf):
        return pdf + "#page=" + str(entry["page"])
    return url


def verify(base):
    data = json.loads(Path("src/data/papers.json").read_text(encoding="utf-8"))
    copies = json.loads(Path("src/data/paper-copies.json").read_text(encoding="utf-8"))
    locations = json.loads(Path("editorial/learning-studio/reading-copies.json").read_text(encoding="utf-8"))
    assert set(copies).issubset({row['id'] for row in data})
    assert copies == {r['id']: {'url': r['url'], 'pages': r['pages']} for r in locations}
    for row in locations:
        assert row['url'].startswith('https://') and '#' not in row['url']
        if row['pages']:
            for n, page in enumerate(row['pages']):
                if page is not None:
                    assert page in row['matches'][n] and 0 < page <= row['numPages']
        else:
            assert row['titleVerified'] and row['type'] == 'preprint'
    chart_file = Path("editorial/learning-studio/paper-reviews/chart-pages.json")
    issued = {c['id']: [(n, c['source'] + '#page=' + str(n)) for n in c['pages']]
              for c in json.loads(chart_file.read_text(encoding='utf-8'))["items"]}
    tally = Counter()
    plots, models, lines, charts, tasks = {}, {}, {}, {}, {}
    assert len(data) == len({p['id'] for p in data}) == 200
    for item in data:
        name = item["id"]
        targets = [expected_source(item["url"], spot) for spot in item["where"]]
        for lang in ("en", "zh"):
            path = base / lang / "papers" / name / "index.html"
            reader = Reader()
            reader.feed(path.read_text(encoding="utf-8"))
            reader.close()
            assert reader.chart_links == issued.get(name, []), (path, 'chart pages')
            tally.update(chart_pages=len(reader.chart_links))
            article = item[lang]
            expected = [(f"finding-{i+1}", text(v)) for i, v in enumerate(article["found"])]
            expected.append(("limits", text(article["limits"])))
            assert reader.claims == dict(enumerate(expected)), (path, "rendered findings")
            assert reader.citations == dict(enumerate(targets)), (path, "source edition or locator")
            edition = copies.get(name)
            if edition:
                pages = edition['pages'] or [None]*len(targets)
                assert len(pages) == len(targets)
                expected_copy = {i: edition['url']+(f'#page={p}' if p else '') for i,p in enumerate(pages)}
                assert reader.copies == expected_copy, (path, 'copy edition')
                assert reader.alternates == [item['url'] if edition['pages'] else edition['url']]
                tally.update(secondary_editions=1, extra_locators=sum(bool(p) for p in pages))
            else:
                assert not reader.copies and not reader.alternates, path
            terms = {f"term-{i+1}": (text(d["term"]), text(d["means"]))
                     for i, d in enumerate(article["words"])}
            assert reader.glossary == terms, (path, "definitions")
            for key in [v[0] for v in expected] + list(terms):
                assert reader.ids[key] == 1, (path, key)
            for href, i in reader.words:
                assert href == f"#term-{i+1}" and href[1:] in terms, (path, href)
            assert reader.ids["qkv"] == int(name == "attention-all-you-need"), (path, "QKV")
            assert len(reader.plots) == reader.ids["try"] <= 1, (path, reader.plots)
            for key in ['research', 'research-question', 'paper-questions', 'paper-line-notes',
                        'paper-notation', 'paper-formula', 'paper-display',
                        'predict', 'predict-title', 'predict-metric', 'predict-result',
                        'sequence', 'sequence-label', 'path-answer']:
                assert reader.ids[key] == 1, (path, key, reader.ids[key])
            assert reader.ids['try'] + reader.ids['model'] == 1, (path, 'one example')
            assert len(reader.models) == reader.ids['model'], (path, 'model')
            assert reader.python == 1, (path, 'one editable Python example')
            endpoint = f'/{lang}/examples/papers/{name}.ipynb'
            assert reader.notebooks == [(endpoint, f'{name}-{lang}.ipynb')], (path, 'notebook link')
            book = json.loads((base / endpoint[1:]).read_bytes())
            assert book['metadata']['aiwiki']['paper'] == name, (path, 'notebook id')
            assert book['metadata']['aiwiki']['locale'] == lang, (path, 'notebook language')
            meta = book['metadata']['aiwiki']
            assert isinstance(meta['step'], int) and meta['step'] > 0, (path, 'step')
            fragment = f'#route-{meta["sequence"]}'
            assert f'href="/{lang}/papers/{fragment}"' in path.read_text(encoding='utf-8'), path
            sections = {c['id']: c['source'] for c in book['cells']}
            assert 'sequence' in sections and 'path-answer' in sections, path
            assert reader.ids['seq-notation'] == int('$$' in sections['path-answer']), path
            tally.update(notebooks=1, sequence_steps=1, solution_equations=reader.ids['seq-notation'])
            assert len(reader.predictions) == 1 and reader.predictions[0][0] == name, path
            assert reader.predictions[0][1] in ('up', 'down', 'same'), path
            assert reader.guesses == ['up', 'same', 'down'], (path, 'choices')
            assert [k for k, _ in reader.runs] == ['A', 'B'], path
            runs = [url for _, url in reader.runs]
            assert len(set(runs)) == 2, (path, 'two different settings')
            pattern = r'\?case=\d+&part=3#model' if reader.models else r'\?sample=\d+(?:&focus=1)?#try'
            assert all(re.fullmatch(pattern, url) for url in runs), (path, runs)
            expected_steps = [
                url.replace('part=3', f'part={i}') if reader.models else
                url.replace('#try', f'&part={i}#studio-steps')
                for i in range(1, 4) for url in runs
            ]
            assert reader.active_step == ['1'], (path, reader.active_step)
            studio = int(not reader.models)
            assert reader.ids['studio-steps'] == reader.ids['walk-explanation'] == studio
            assert reader.studio_buttons == 3 * studio, (path, 'step controls')
            assert reader.inspections == expected_steps, (path, 'step links')
            assert reader.claim_checks in (['A'], ['B']), (path, 'claim key')
            assert 'claim-choice' in sections and (' · ' + reader.claim_checks[0] + '**') in sections['answers'], path
            assert reader.ids['row-work'] == int(name not in issued) == int('row-work' in sections), path
            assert reader.row_steps == list(range(sections.get('row-work','').count('\\longrightarrow'))), path
            tally.update(claim_checks=1, derived_charts=reader.ids['row-work'], derived_rows=len(reader.row_steps))
            task = (reader.predictions[0][1], runs, reader.inspections, reader.claim_checks)
            assert task == tasks.setdefault(name, task), (path, 'bilingual answer or setting mismatch')
            assert reader.frames == [f'{k}-{j}' for k in range(3) for j in range(2)], path
            assert reader.frame_links == expected_steps, (path, 'picture links')
            tally.update(predictions=1, step_links=len(expected_steps), comparison_frames=len(reader.frames))
            if reader.models:
                assert models.setdefault(name, reader.models[0]) == reader.models[0], (path, 'diagram')
            assert reader.line_count == lines.setdefault(name, reader.line_count) > 0, (path, 'line count')
            assert len(reader.reviews) == 1 and reader.reviews[0] in ['reported', 'example'], path
            assert charts.setdefault(name, reader.reviews[0]) == reader.reviews[0], path
            tally.update(models=len(reader.models), explanations=reader.line_count, programs=reader.python,
                         **{reader.reviews[0]: 1})
            if reader.plots:
                assert plots.setdefault(name, reader.plots[0]) == reader.plots[0], (path, "plot")
            tally.update(guides=1, findings=len(expected)-1, limits=1, terms=len(terms),
                         inline_links=len(reader.words), plots=len(reader.plots),
                         pdf_targets=sum("#page=" in x for x in targets))
    assert len(plots) == len(set(plots.values())) == 21, "coverage of plotted experiments"
    assert len(models) == len(set(models.values())) == 179, "coverage of numerical models"
    assert set(plots).isdisjoint(models) and len(lines) == len(charts) == 200
    print(json.dumps(tally, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    verify(Path(sys.argv[1] if len(sys.argv) > 1 else 'dist'))
