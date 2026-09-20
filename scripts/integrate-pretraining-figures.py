"""One-shot 012i figure evidence binding and reversible insertion; no publication."""
from pathlib import Path
import difflib, hashlib, html, json, shutil, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
CAPTIONS={'encoder-decoder-llm': ('A three-parameter source reader learns the requested positions while retaining a measurable loss gap.', '三个参数的源读出学会请求位置，同时保留可测量的损失差。'), 'bert': ('Selection, observed corruption and population rates have different meanings; the separate NSP example retains sampling ambiguity.', '选择、实际破坏结果和总体比例含义不同；独立NSP例子保留采样歧义。'), 'gpt': ('Parameter updates and conditioning change different objects; the two toy mechanisms are not a performance comparison.', '参数更新与条件化改变不同对象；两个教学机制不是性能对比。'), 't5': ('The missing spans move into an ordered sentinel target; both source and target lengths can be checked from the actual tokens.', '缺失片段进入有序哨兵目标；源与目标长度都能从实际词元核对。'), 'pretraining-objectives': ('The same joint distribution gives different optimal losses when the visible evidence or target factorization changes.', '同一联合分布在可见证据或目标分解改变时，会得到不同最优损失。'), 'next-token-prediction': ('Document boundaries, loss denominators and EOS each change what is counted; the displayed mask preserves independent examples.', '文档边界、损失分母和EOS分别改变计数；图中掩码保持样本独立。'), 'masked-language-modeling': ('Compatible conditional scores need not form the original joint; masking and normalization units also change pseudo-perplexity.', '相容条件分数未必组成原联合；掩码与归一化单位也会改变伪困惑度。')}
def main():
    report=P/'figure-insertion-012i.json';assert not report.exists()
    old=json.loads((P/'checkpoint-012i-drafts.json').read_text())
    for name,digest in old['files'].items():assert sha(R/name)==digest,('Stale draft',name)
    source=Path('/private/tmp/aiwiki-012i-figures-reviewed');browser=json.loads((source/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==42 and not browser['errors']
    dest=P/'figure-evidence-012i';shutil.copytree(source,dest)
    shutil.copytree('/private/tmp/aiwiki-012i-figures-initial',P/'figure-revisions-012i/browser-initial')
    observed={}
    for topic in CAPTIONS:
        observed[topic]={'screenshots':[str((dest/f'{topic}-{suffix}.png').relative_to(R)) for suffix in ('zh-390','en-1536')], 'method':'Single AI author actually viewed both final screenshots; checked bilingual labels, axes, visible numeric limits, unclipped text and preserved counterexamples. Other viewport variants checked by browser geometry, not claimed visually inspected.'}
    (dest/'observations.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2)+'\n')
    files=list(dest.glob('*'))+[R/'scripts/render-pretraining-examples.py',R/'scripts/render-position-models-examples.py',R/'scripts/check-figure-group.mjs',R/'tests/test_pretraining_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-012i-reviewed.txt',P/'settings-012i.json']
    for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
    evidence=dict(status='passed',numericTests=15,responsiveCases=42,actuallyViewedScreenshots=14,scope='Computed figures and isolated figure harness; full article pages still pending.',files={str(f.relative_to(R)):sha(f) for f in files})
    (P/'checkpoint-012i-figures.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
    records={};patch=[];changes={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            p=P/'drafts-012i'/topic/(lang+'.mdx');before=p.read_text();anchor='<h2 id="theory">';assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(p.relative_to(R));records[name]=dict(before=sha(p),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[p]=after
    (P/'figure-insertion-012i.patch').write_text(''.join(patch))
    for p,s in changes.items():p.write_text(s)
    report.write_text(json.dumps(dict(status='passed',scope='Only fourteen figure blocks inserted; exact blocks reverse to prior drafts.',files=records),ensure_ascii=False,indent=2)+'\n')
    print('Fourteen figures inserted; prior draft bytes preserved; no production change.')
if __name__=='__main__':main()
