"""Check bilingual routes, citations and downloads in a static AI Wiki build.

No network access. Compare linked URLs to the edition of record. Compare
each notebook to the exact bytes in the linked offline reader.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZipFile
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'editorial/learning-studio/paper-reviews'
DATA = ROOT / 'src/data'
SECTIONS = {'predict', 'paper-key', 'paper-formula', 'paper-display', 'run-compare', 'rc-view',
            'research', 'paper-questions', 'paper-terms', 'paper-read'}
PACK = '/examples/ai-wiki-papers.zip'


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.language = None
        self.ids = set()
        self.links = set()
        self.alternates = []
        self.canonical = []
        self.switch = []
        self.downloads = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        href = attrs.get('href') or ''
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag == 'html':
            self.language = (attrs.get('lang') or '').split('-')[0]
        if tag == 'a':
            self.links.add(href)
            if 'data-language-switch' in attrs:
                self.switch.append(href)
            if 'download' in attrs:
                self.downloads.append((href, attrs['download']))
        if tag == 'link' and attrs.get('rel') == 'alternate':
            self.alternates.append((attrs.get('hreflang') or '', urlsplit(href).path))
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical.append(urlsplit(href).path)


def route(lang, key=''):
    return f'/{lang}/papers/' + (key + '/' if key else '')


def read(site, lang, other, key=''):
    path = route(lang, key)
    page = Links()
    page.feed((site / path[1:] / 'index.html').read_text(encoding='utf-8'))
    page.close()
    assert page.language == lang, (path, page.language)
    assert page.switch == [route(other, key)], (path, page.switch)
    assert page.canonical == [path], (path, page.canonical)
    assert sorted(page.alternates) == [
        ('en', route('en', key)), ('x-default', route('en', key)), ('zh', route('zh', key))
    ], (path, page.alternates)
    return page


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def check(site, archive):
    manifest = load(REVIEW / 'manifest.json')['items']
    keys = {p['id'] for p in manifest}
    charts = load(DATA / 'paper-chart-pages.json')
    assert len(manifest) == len(keys) == 200
    assert set(charts) == set(load(DATA / 'paper-chart-questions.json')) <= keys
    assert len(charts) == 148
    stats = Counter()
    for lang, other in [('en', 'zh'), ('zh', 'en')]:
        index = read(site, lang, other)
        on_disk = {p.parent.name for p in (site / lang / 'papers').glob('*/index.html')}
        assert on_disk == keys, (lang, on_disk ^ keys)
        missing = {route(lang, key) for key in keys} - index.links
        assert not missing, (lang, missing)
        assert index.downloads == [(PACK, 'AI-Wiki-papers-offline.zip')], index.downloads
        stats['indexes'] += 1
        for row in manifest:
            key = row['id']
            path = route(lang, key)
            page = read(site, lang, other, key)
            assert SECTIONS <= page.ids, (path, SECTIONS - page.ids)
            assert ('compare-task' in page.ids) == (key in charts), path
            original = row['original']
            required = {original, row['companion']['url']}
            pages = {original + '#page=' + str(p) for p in charts.get(key, [])}
            assert required | pages <= page.links, (path, (required | pages) - page.links)
            notebook = f'/{lang}/examples/papers/{key}.ipynb'
            assert set(page.downloads) == {(notebook, f'{key}-{lang}.ipynb')}, (path, page.downloads)
            assert (site / notebook[1:]).read_bytes() == archive.read(f'{lang}/{key}.ipynb'), path
            stats.update(guides=1, citations=len(required), chart_pages=len(pages), notebooks=1)
    return stats


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Use Python without -O so that assertions run.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dist', nargs='?', type=Path, default=ROOT / 'dist')
    args = parser.parse_args()
    with ZipFile(args.dist / PACK[1:]) as library:
        print('Verified paired destinations', dict(check(args.dist, library)))
