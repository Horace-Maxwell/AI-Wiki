"""Check rendered guides using the optional Jupyter environment.

Run after check-paper-notebooks.mjs --dist --nbformat. This script accepts only
the notebooks in this checkout's current build. It never rewrites a notebook.
An explicit --kernel replays checked code cells via a local Python kernel in
a temporary directory. As with the repository tests, use a trusted checkout.
"""

import argparse
import base64
from collections import Counter
from html import unescape
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import nbformat
from bs4 import BeautifulSoup
from nbconvert import HTMLExporter

ROOT = Path(__file__).resolve().parents[1]


def check_page(path, exporter, result):
    book = nbformat.read(path, as_version=4)
    meta = book.metadata.aiwiki
    assert meta.paper == path.stem and meta.locale == path.parents[2].name, path
    by_id = {cell.id: cell for cell in book.cells}
    assert len(by_id) == len(book.cells)
    body, _ = exporter.from_notebook_node(book)
    html = BeautifulSoup(body, 'html.parser')
    assert len(html.find_all('h1')) == 1, path
    tables = html.find_all('table')
    assert len(tables) == 3, (path, len(tables))
    assert len(tables[0].select('tbody tr')) == 3, path
    assert len(tables[1].select('tbody tr')) >= 3, path
    for ix, section in enumerate(['reason', 'mechanism', 'evidence']):
        lines = by_id[section].source.splitlines()
        expected_rows = sum(line.startswith('|') for line in lines) - 2
        actual_rows = len(tables[ix].select('tbody tr'))
        assert actual_rows == expected_rows, (path, section, expected_rows, actual_rows)
        result[section + '_rows'] += actual_rows
    expected_images = Counter()
    urls = set()
    code = []
    for cell in book.cells:
        if cell.cell_type == 'code':
            assert not cell.outputs and cell.execution_count is None
            code.append(cell)
            continue
        urls.update(re.findall(r'\]\(<(https://[^>]+)>\)', cell.source))
        for record in cell.get('attachments', {}).values():
            expected_images[record['image/png']] += 1
    assert len(code) == 4
    # nbconvert's Markdown pass must preserve TeX, including < and >,
    # row breaks, percent signs and commands with underscores.
    def equations(text):
        return re.findall(r'\$\$\n(.*?)\n\$\$', text, re.S)
    expected_tex = [expression for cell in book.cells if cell.cell_type == 'markdown'
                    for expression in equations(cell.source)]
    rendered_tex = equations(html.get_text())
    assert expected_tex and expected_tex == rendered_tex, (
        path, len(expected_tex), len(rendered_tex),
        next(((a, b) for a, b in zip(expected_tex, rendered_tex) if a != b), None))
    result['tex_blocks'] += len(rendered_tex)
    actual_images = Counter()
    prefix = 'data:image/png;base64,'
    for tag in html.find_all('img'):
        assert tag['src'].startswith(prefix) and tag['alt'].strip(), path
        data = tag['src'][len(prefix):]
        assert base64.b64decode(data, validate=True).startswith(b'\x89PNG\r\n\x1a\n')
        actual_images[data] += 1
    assert actual_images == expected_images, (path, actual_images.total(), expected_images.total())
    assert 'attachment:' not in body
    targets = {unescape(a['href']) for a in html.select('a[href]')}
    assert urls and not (urls - targets), (path, urls - targets)
    result['images'] += actual_images.total()
    result['urls'] += len(urls)
    result['rendered'] += 1
    return code


def kernel_run(sets, result):
    from nbclient import NotebookClient
    from nbformat.v4 import new_code_cell, new_notebook

    # Start one local kernel. Clear the user namespace before each guide
    # so that a missing import or name cannot be supplied by another paper.
    cells = []
    for i, (_, blocks) in enumerate(sets):
        cells.append(new_code_cell('%reset -f', id=f'guide-{i}-reset'))
        for block in blocks:
            # Different guide files use stable IDs such as 'start-code'.
            # Prefix only the temporary concatenation, not the distributed files.
            cells.append(new_code_cell(block.source, id=f'guide-{i}-{block.id}'))
    with TemporaryDirectory(prefix='aiwiki-notebook-') as cwd:
        client = NotebookClient(
            new_notebook(cells=cells), kernel_name='python3', timeout=30,
            resources={'metadata': {'path': cwd}}, allow_errors=False,
            record_timing=False, store_widget_state=False,
        )
        executed = client.execute()
    for i, (name, _) in enumerate(sets):
        blocks = executed.cells[5 * i + 1:5 * (i + 1)]
        assert len(blocks) == 4 and all(b.execution_count for b in blocks), name
        outputs = [o for b in blocks for o in b.outputs]
        assert all(o.output_type == 'stream' and o.name == 'stdout' for o in outputs), name
        assert len(''.join(o.text for o in outputs).splitlines()) == 8, name
        result['kernel_cells'] += len(blocks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kernel', action='store_true', help='Run the validated site examples in IPython.')
    args = parser.parse_args()
    exporter = HTMLExporter(template_name='basic')
    stats = Counter()
    sets = []
    for lang in ('en', 'zh'):
        paths = sorted((ROOT / 'dist' / lang / 'examples' / 'papers').glob('*.ipynb'))
        assert len(paths) == 200, (lang, len(paths))
        for path in paths:
            sets.append((lang + '/' + path.stem, check_page(path, exporter, stats)))
            if len(sets) % 50 == 0:
                print('Checked Jupyter HTML', len(sets), flush=True)
    if args.kernel:
        kernel_run(sets, stats)
    print(dict(stats), flush=True)


if __name__ == '__main__':
    main()
