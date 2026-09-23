"""Add twelve reversible figure blocks after actual isolated visual review.

All preconditions are checked before copies or MDX edits. No publication.
"""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'
CAPTIONS = {
    'knowledge-graphs': ('Distinct identities, source assertions and a two-edge workplace query; the path does not establish residence.', '区分身份与来源断言，再查询两边工作地点路径；路径不能证明居住地。'),
    'rdf-sparql': ('Five distinct triples produce two matching bindings and two projected rows; DISTINCT retains one row.', '五个不同三元组产生两个匹配绑定、两行投影结果；DISTINCT才保留一行。'),
    'entity-linking': ('The same Mercury mention selects different candidates with context; missing candidates and low-evidence decisions remain visible.', '同一Mercury提及随上下文选择不同候选，并明确显示候选缺失与证据不足。'),
    'knowledge-graph-completion': ('Known-answer filtering changes ranks and MRR without changing scores; tied ranks use an explicit convention.', '已知答案过滤改变排名和MRR，评分未变；并列排名采用明确约定。'),
    'transe': ('An actual TransE training trace and a separate two-tail geometric example, with both arrows leaving the shared translated head.', '真实TransE训练轨迹与独立双尾几何例；两支箭头均从共享的平移后头向量出发。'),
    'knowledge-graph-embeddings': ('DistMult and ComplEx trained on opposite directional labels, with shared score scales and explicit parameter counts.', 'DistMult与ComplEx在相反方向标签上训练，评分使用共同标尺，并注明不同参数数量。'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    report = P/'figure-insertion-014e.json'
    checkpoint = P/'checkpoint-014e-figures.json'
    patch = P/'figure-insertion-014e.patch'
    dest = P/'figure-evidence-014e'
    assert not any(p.exists() for p in [report, checkpoint, patch, dest])
    previous = json.loads((P/'checkpoint-014e-drafts.json').read_text())
    for name, digest in previous['files'].items():
        assert sha(R/name) == digest, ('Stale draft input', name)
    numeric = P/'figure-tests-014e-reviewed.txt'
    assert 'Ran 14 tests' in numeric.read_text() and numeric.read_text().rstrip().endswith('OK')
    source = Path('/private/tmp/aiwiki-014e-figures-reviewed')
    browser = json.loads((source/'report.json').read_text())
    assert browser['status'] == 'passed' and len(browser['results']) == 36 and not browser['errors']
    directly_reviewed = {'transe-zh-390.png', 'transe-en-1536.png', 'rdf-sparql-zh-390.png', 'entity-linking-zh-390.png', 'entity-linking-en-1536.png'}
    observations = {}
    for topic in CAPTIONS:
        shots = []
        for suffix in ['zh-390', 'en-1536']:
            name = f'{topic}-{suffix}.png'
            assert (source/name).exists()
            if name not in directly_reviewed:
                assert (source/name).read_bytes() == (Path('/private/tmp/aiwiki-014e-figures')/name).read_bytes()
            shots.append(dict(path=str((dest/name).relative_to(R)), sha256=sha(source/name), method='Directly viewed final capture' if name in directly_reviewed else 'Byte-identical to directly viewed initial capture'))
        observations[topic] = dict(screenshots=shots, scope='Single AI author checked labels, values, source/identity separation, matrix signs, query multiplicity and geometry. Isolated figure, not final article review.')
    records = {}; changes = {}; diffs = []
    for topic, captions in CAPTIONS.items():
        for lang, caption in zip(['en', 'zh'], captions):
            path = P/'drafts-014e'/topic/(lang+'.mdx')
            before = path.read_text(); anchor = '<h2 id="theory">'
            assert before.count(anchor) == 1 and 'data-generative-figure' not in before
            height = ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block = f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption, quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after = before.replace(anchor, block+anchor, 1)
            assert after.replace(block, '', 1) == before
            name = str(path.relative_to(R))
            records[name] = dict(before=sha(path), after=hashlib.sha256(after.encode()).hexdigest(), block=block)
            changes[path] = after
            diffs.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile=name+' (before)', tofile=name))
    # Copy the reviewed evidence only after every mutation input has passed.
    shutil.copytree(source, dest)
    with (dest/'observations.json').open('x') as f:
        json.dump(observations, f, ensure_ascii=False, indent=2); f.write('\n')
    scripts = ['render-knowledge-graph-examples.py', 'render-vector-index-examples.py', 'render-finetuning-examples.py', 'render-training-data-examples.py', 'render-pretraining-examples.py', 'render-position-models-examples.py', 'render-codecs-metrics-examples.py', 'render-audio-foundations-examples.py', 'render-language-task-examples.py', 'render-structured-nlp-examples.py', 'check-figure-group.mjs']
    files = set(dest.iterdir()) | {R/'scripts'/n for n in scripts}
    files.update([Path(__file__), numeric, P/'figure-browser-014e-reviewed.txt', R/'tests/test_knowledge_graph_figures.py', R/'tests/computed_figure_checks.py', P/'settings-014e.json'])
    files.update(f for f in (P/'figure-revisions-014e').rglob('*') if f.is_file())
    for topic in CAPTIONS:
        files.update((R/'public/examples/generative'/topic).iterdir())
    with checkpoint.open('x') as f:
        json.dump(dict(status='passed', numericTests=14, responsiveCases=36, actuallyViewedCurrentScreenshots=12,
                       browser='Browser plugin not available; installed Chrome through repository Playwright; existing4323 preview.',
                       scope='Twelve selected captures viewed; seven byte-identical prior captures and five final captures re-viewed. TransE arrow correction retained with initial inputs and images. Isolated figures only.',
                       files={str(p.relative_to(R)): sha(p) for p in sorted(files)}), f, indent=2); f.write('\n')
    with patch.open('x') as f: f.write(''.join(diffs))
    for path, text in changes.items(): path.write_text(text)
    with report.open('x') as f:
        json.dump(dict(status='passed', scope='Twelve reversible figure blocks, no other draft edits or publication.', files=records), f, ensure_ascii=False, indent=2); f.write('\n')
    print('Twelve reversible figure blocks inserted; production count unchanged.')


if __name__ == '__main__':
    main()
