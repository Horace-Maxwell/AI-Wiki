"""Insert twelve reversible 014h figure blocks after numerical and visual review."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={'monte-carlo-rl': ('Repeated visits change the average; a separate training run compares first-visit and every-visit estimates with fresh-seed evaluation and a known-model value.', '重复访问改变平均值；另一个训练实验把首次访问、每次访问估计与新种子评估及已知模型价值作比较。'), 'temporal-difference': ('Two episodes show a reward moving back to an earlier state. A separate boundary example distinguishes collection cutoff from true termination.', '两个回合展示奖励向较早状态传播；单独的边界例子区分采集截断与真正终止。'), 'sarsa': ('The sampled next action sets the SARSA target. Learned action values and model-derived state values are shown separately.', '已采样的下一动作决定SARSA目标；学到的动作价值与模型推导的状态价值分别展示。'), 'n-step-returns': ('Fixed-table targets change with the horizon; the two-step replay records when each update becomes available, including the terminal flush.', '固定价值表下的目标随步数变化；两步回放记录各次更新何时可用，包括终止时剩余更新。'), 'eligibility-traces': ('Accumulating and replacing traces remember repeated visits differently; the final TD error updates both using the same earlier values.', '累积迹与替换迹对重复访问的记忆不同；最后一次TD误差基于相同的此前价值更新两种迹。'), 'td-lambda': ('The finite lambda mixture retains its complete-return tail. Frozen-table forward and backward updates agree; ordinary online traces can differ.', '有限lambda混合保留完整回报的尾权重；冻结价值表时前后向更新一致，普通在线迹可能得到不同结果。')}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    report=P/'figure-insertion-014h.json';patch=P/'figure-insertion-014h.patch';dest=P/'figure-evidence-014h'
    assert not any(p.exists() for p in [report,patch,dest])
    previous=json.loads((P/'checkpoint-014h-drafts.json').read_text())
    assert previous['status']=='passed' and previous['actualMDXTests']==72
    for name,value in previous['files'].items():assert sha(R/name)==value, name
    inputs=json.loads((P/'figure-inputs-014h-initial.json').read_text())
    for name,value in inputs.items():assert sha(R/name)==value, name
    numeric=(P/'figure-tests-014h-initial.txt').read_text()
    assert 'Ran 12 tests' in numeric and numeric.rstrip().endswith('OK')
    cache=Path('/private/tmp/aiwiki-014h-figures-initial');browser=json.loads((cache/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    observations={}
    for topic in CAPTIONS:
        rows=[]
        for suffix in ['zh-390','en-1536']:
            name=f'{topic}-{suffix}.png'
            rows.append(dict(file=name,sha256=sha(cache/name),method='Directly viewed current capture'))
        observations[topic]=dict(screenshots=rows,reviewer='Single AI author',observations='Checked visit counts, sampled targets, update timing, trace curves, finite tail weights and zoomed value axes; text and layout readable. Separate figure harness, not full article acceptance.')
    changes={};records={};diff=[]
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(['en','zh'],captions):
            path=P/'drafts-014h'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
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
