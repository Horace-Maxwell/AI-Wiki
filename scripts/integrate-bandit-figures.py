"""Insert ten reversible 014i figure blocks after numerical and visual review."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={'exploration-exploitation': ('Uniform exploration can choose a greedy arm. A separate 30-seed experiment compares four schedules; the two-button lock is another example.', '均匀探索也会选到贪心臂；另一个30种子实验比较四种探索速度，双按钮锁定是独立例子。'), 'multi-armed-bandits': ('The same six observations yield mean-gap loss1.15, reward-noise contribution−0.95 and observed shortfall0.20; a lucky optimal arm can have negative shortfall.', '同六条观测给出均值差损失1.15、奖励噪声贡献−0.95和观测收益差0.20；好运最优臂也可能有负收益差。'), 'ucb': ('Empirical means and radii sum to the UCB indices. A simulated mean, an expected-regret bound and a pathwise bound have different meanings.', '经验均值与半径相加得到UCB指数；模拟均值、期望遗憾上界与路径上界的含义不同。'), 'thompson-sampling': ('Posterior parameter densities determine action-selection probabilities. Repeated draws without feedback do not update the posterior; the learning comparison uses new observations.', '后验参数密度决定动作选择概率；无反馈的重复抽样不更新后验，另一个学习比较使用新观测。'), 'contextual-bandits': ('Conditioning on context changes the best action. Fresh uniform-log replay estimates a frozen policy; nonuniform matching illustrates a separate selection bias.', '条件化上下文改变最佳动作；新均匀日志回放估计冻结策略，非均匀匹配另行展示筛选偏差。')}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    report=P/'figure-insertion-014i.json';patch=P/'figure-insertion-014i.patch';dest=P/'figure-evidence-014i'
    assert not any(p.exists() for p in [report,patch,dest])
    previous=json.loads((P/'checkpoint-014i-drafts.json').read_text())
    assert previous['status']=='passed' and previous['actualMDXTests']==70
    for name,value in previous['files'].items():assert sha(R/name)==value, name
    inputs=json.loads((P/'figure-inputs-014i-final.json').read_text())
    for name,value in inputs.items():assert sha(R/name)==value, name
    numeric=(P/'figure-tests-014i-final.txt').read_text()
    assert 'Ran 12 tests' in numeric and numeric.rstrip().endswith('OK')
    cache=Path('/private/tmp/aiwiki-014i-figures-final');browser=json.loads((cache/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    observations={}
    for topic in CAPTIONS:
        rows=[]
        for suffix in ['zh-390','en-1536']:
            name=f'{topic}-{suffix}.png'
            identical=topic in ['ucb','thompson-sampling','contextual-bandits'] and suffix=='zh-390'
            earlier=P/'figure-evidence-014i-reviewed'/name
            if identical:assert (cache/name).read_bytes()==earlier.read_bytes()
            rows.append(dict(file=name,sha256=sha(cache/name),method='Byte-identical to directly viewed reviewed capture' if identical else 'Directly viewed final capture',comparisonSHA256=sha(earlier) if identical else None))
        observations[topic]=dict(screenshots=rows,reviewer='Single AI author',observations='Checked action probabilities, sample means/SE, signed reward accounting, mean-plus-radius indices, posterior densities and contextual selection bias; scopes and text readable. Separate figure harness, not full article acceptance.')
    changes={};records={};diff=[]
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(['en','zh'],captions):
            path=P/'drafts-014i'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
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
    with report.open('x') as f:json.dump(dict(status='passed',numericTests=12,responsiveCases=30,actuallyViewedCurrentScreenshots=10,directlyViewedFinalCaptures=7,byteIdenticalToViewedCaptures=3,scope='Ten reversible insertions; no other manuscript changes or publication.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
    print('Ten reviewed figure blocks inserted; publication still pending.')


if __name__=='__main__':main()
