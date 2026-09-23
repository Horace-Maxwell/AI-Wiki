"""Insert twelve reversible 014g figure blocks after numerical and visual review."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={
    'reinforcement-learning': ('Three rules are tried through interaction; an independent seed and an exact model provide separate checks.', '通过交互试三条规则；新种子与精确模型分别提供对照。'),
    'rewards-returns': ('A per-step charge reverses two routes; potential shaping and cutoff bootstrapping depend on endpoint conditions.', '每步收费使两条路线的偏好反转；势函数塑形与截断自举还取决于终点条件。'),
    'policies-values': ('State values average action values. Discounted occupancy includes terminal self-loops; two randomization protocols produce different returns.', '状态价值平均动作价值；折扣占据保留终止自循环，两种随机化协议产生不同回报。'),
    'policy-evaluation': ('Two update orders evaluate the same policy; identical log-error axes compare actual errors and current-residual certificates.', '两种更新顺序评估同一策略；相同对数误差标尺比较实际误差与当前残差证书。'),
    'policy-iteration': ('Two improvements lead through three evaluated rules. A separate one-state example shows the cost of a nonzero tie tolerance.', '两次改进得到三条已评估规则；另一个单状态例子展示非零同分容差留下的损失。'),
    'value-iteration': ('The extracted actions stabilize before the values do; changing discount changes both the objective and the observed iteration count.', '提取的动作先于价值稳定；改变折扣既改变目标，也改变本例的迭代次数。'),
}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    report=P/'figure-insertion-014g.json';patch=P/'figure-insertion-014g.patch';dest=P/'figure-evidence-014g'
    assert not any(p.exists() for p in [report,patch,dest])
    previous=json.loads((P/'checkpoint-014g-drafts.json').read_text())
    assert previous['status']=='passed' and previous['actualMDXTests']==72
    for name,value in previous['files'].items():assert sha(R/name)==value, name
    numeric=(P/'figure-tests-014g-reviewed.txt').read_text()
    assert 'Ran 12 tests' in numeric and numeric.rstrip().endswith('OK')
    cache=Path('/private/tmp/aiwiki-014g-figures-initial');browser=json.loads((cache/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    observations={}
    for topic in CAPTIONS:
        rows=[]
        for suffix in ['zh-390','en-1536']:
            name=f'{topic}-{suffix}.png'
            if topic not in ['reinforcement-learning','value-iteration']:
                assert (cache/name).read_bytes()==(Path('/private/tmp/aiwiki-014g-figures-initial')/name).read_bytes()
            rows.append(dict(file=name,sha256=sha(cache/name),method='Directly viewed final capture' if topic in ['reinforcement-learning','value-iteration'] else 'Byte-identical to directly viewed earlier capture'))
        observations[topic]=dict(screenshots=rows,reviewer='Single AI author',observations='Checked displayed returns, units, negative bars, occupancy, log errors, bounds, policy steps and mobile/desktop text. Separate figure harness, not the full article.')
    changes={};records={};diff=[]
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(['en','zh'],captions):
            path=P/'drafts-014g'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
            assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            changes[path]=after;diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
    shutil.copytree(cache,dest)
    with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
    with patch.open('x') as f:f.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as f:json.dump(dict(status='passed',numericTests=12,responsiveCases=36,actuallyViewedCurrentScreenshots=12,scope='Twelve reversible insertions; no other manuscript changes or publication.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
    print('Twelve reviewed figure blocks inserted; publication still pending.')


if __name__=='__main__':main()
