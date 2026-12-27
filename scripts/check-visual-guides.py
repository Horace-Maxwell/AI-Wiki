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
        self.copies = {}
        self.alternates = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        name = a.get('id', '')
        if name:
            self.ids[name] += 1
        if a.get('data-plot'):
            self.plots.append(a['data-plot'])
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
    tally = Counter()
    plots = {}
    for item in data:
        name = item["id"]
        targets = [expected_source(item["url"], spot) for spot in item["where"]]
        for lang in ("en", "zh"):
            path = base / lang / "papers" / name / "index.html"
            reader = Reader()
            reader.feed(path.read_text(encoding="utf-8"))
            reader.close()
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
            if reader.plots:
                assert plots.setdefault(name, reader.plots[0]) == reader.plots[0], (path, "plot")
            tally.update(guides=1, findings=len(expected)-1, limits=1, terms=len(terms),
                         inline_links=len(reader.words), plots=len(reader.plots),
                         pdf_targets=sum("#page=" in x for x in targets))
    assert len(plots) == len(set(plots.values())) == 21, "coverage of plotted experiments"
    print(json.dumps(tally, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    verify(Path(sys.argv[1] if len(sys.argv) > 1 else 'dist'))
