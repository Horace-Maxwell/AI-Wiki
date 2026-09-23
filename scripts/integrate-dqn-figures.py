"""Insert six reversible 014j figure blocks after numerical and actual visual review."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'
CAPTIONS = {
    'dqn': ('The exact four-state values provide a baseline. Eight fixed seeds produce four optimal and four early-exit policies; the mean return is0.4645.',
            '四状态精确价值提供参照；八个固定种子中，四次得到最优策略、四次仍提前退出，平均回报0.4645。'),
    'experience-replay': ('The same retained rows have different physical and chronological orders. With replacement, three draws from three rows repeat an index with probability7/9.',
                          '同三行的物理槽位与时间顺序不同；从三行有放回抽三次，索引重复概率为7/9。'),
    'target-networks': ('Hard-copy timing separates the target used now from the target ready next. The prescribed scalar sequence is not a learning curve; the network example takes one real gradient step.',
                        '硬复制区分本次使用与下次准备的目标；规定标量序列不是学习曲线，网络例子执行一次真实梯度更新。'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    report = P / 'figure-insertion-014j.json'
    patch = P / 'figure-insertion-014j.patch'
    dest = P / 'figure-evidence-014j'
    assert not any(p.exists() for p in [report, patch, dest])
    previous = json.loads((P / 'checkpoint-014j-drafts.json').read_text())
    assert previous['status'] == 'passed' and previous['actualMDXTests'] == 42
    for name, digest in previous['files'].items():
        assert sha(R / name) == digest, name
    inputs = json.loads((P / 'figure-inputs-014j-initial.json').read_text())
    for name, digest in inputs.items():
        assert sha(R / name) == digest, name
    numeric = (P / 'figure-tests-014j-initial.txt').read_text()
    assert 'Ran 11 tests' in numeric and numeric.rstrip().endswith('OK')
    cache = Path('/private/tmp/aiwiki-014j-figures-initial')
    browser = json.loads((cache / 'report.json').read_text())
    assert browser['status'] == 'passed' and len(browser['results']) == 18 and not browser['errors']
    observations = {}
    for topic in CAPTIONS:
        screenshots = [dict(file=f'{topic}-{suffix}.png', sha256=sha(cache / f'{topic}-{suffix}.png'),
                            method='Directly viewed this exact current capture') for suffix in ['zh-390', 'en-1536']]
        observations[topic] = dict(screenshots=screenshots, reviewer='Single AI author',
                                   observations='Actual mobile Chinese and desktop English captures read: labels, scalar values, signed cells and axes fit; data agree with manuscript scope. Separate harness, not final article acceptance.')
    changes, records, diff = {}, {}, []
    for topic, captions in CAPTIONS.items():
        for lang, caption in zip(['en', 'zh'], captions):
            path = P / 'drafts-014j' / topic / (lang + '.mdx')
            before = path.read_text()
            anchor = '<h2 id="theory">'
            assert before.count(anchor) == 1 and 'data-generative-figure' not in before
            height = ET.parse(R / f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block = f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption, quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after = before.replace(anchor, block + anchor, 1)
            assert after.replace(block, '', 1) == before
            name = str(path.relative_to(R))
            records[name] = dict(before=sha(path), after=hashlib.sha256(after.encode()).hexdigest(), block=block)
            changes[path] = after
            diff.extend(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile=name + ' (before)', tofile=name))
    shutil.copytree(cache, dest)
    with (dest / 'observations.json').open('x') as f:
        json.dump(observations, f, ensure_ascii=False, indent=2)
        f.write('\n')
    with patch.open('x') as f:
        f.write(''.join(diff))
    for path, text in changes.items():
        path.write_text(text)
    with report.open('x') as f:
        json.dump(dict(status='passed', numericTests=11, responsiveCases=18,
                       directlyViewedCurrentCaptures=6, scope='Six reversible insertions; no other manuscript changes or publication.', files=records), f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('Six reviewed figure blocks inserted; formal candidate and publication still pending.')


if __name__ == '__main__':
    main()
