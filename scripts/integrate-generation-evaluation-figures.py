"""One-shot 012g figure evidence binding and reversible insertion; no publication."""
from pathlib import Path
import difflib, hashlib, html, json, shutil, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
CAPTIONS={'video-generation': ('Identical frame marginals hide different motion; a second-order count model recovers these ring trajectories.', '相同单帧边缘分布隐藏不同运动；二阶计数模型恢复这些环上轨迹。'), 'multimodal-alignment': ('Lines mark true pairs; nearby unpaired points can fool retrieval, and horizontal anchors leave an unseen direction ambiguous.', '线连接真实配对；靠近的非配对点可能误导检索，水平锚点仍使未见方向存在歧义。'), 'generative-evaluation': ('Finite PRD separates missing and unrelated mass; matching two moments can still leave distributions disjoint.', '有限PRD区分丢失与无关质量；前两阶矩相同仍可能对应互不相交的分布。'), 'synthetic-data-generation': ('Fixed synthetic samples separate classifier utility, distribution fidelity and misleading exact-row matches.', '固定合成样本区分分类用途、分布保真与可能误导的精确行匹配。'), 'generative-memorization': ('Rank saturates before sampling probability; these artificial canaries also distinguish greedy choice from the global mode.', '排名先于采样概率饱和；人工canary还区分贪心选择与全局最高概率序列。'), 'multihead-attention': ('Two trained heads fit an opposite-token teacher; the mean-pool comparison is a restricted baseline.', '两个训练头拟合偏好相反token的教师；均值池化对照是受限基线。')}
def main():
    report=P/'figure-insertion-012g.json';assert not report.exists()
    old=json.loads((P/'checkpoint-012g-drafts.json').read_text())
    for name,digest in old['files'].items():assert sha(R/name)==digest,('Stale draft',name)
    source=Path('/private/tmp/aiwiki-012g-figures-final');browser=json.loads((source/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    dest=P/'figure-evidence-012g';shutil.copytree(source,dest)
    shutil.copytree('/private/tmp/aiwiki-012g-figures-initial',P/'figure-revisions-012g/browser-initial')
    shutil.copytree('/private/tmp/aiwiki-012g-figures-reviewed',P/'figure-revisions-012g/browser-reviewed')
    observed={}
    for topic in CAPTIONS:
        observed[topic]={'screenshots':[str((dest/f'{topic}-{suffix}.png').relative_to(R)) for suffix in ('zh-390','en-1536')], 'method':'Single AI author actually viewed both final screenshots; checked bilingual labels, axes, visible numeric limits, unclipped text and preserved counterexamples. Other viewport variants checked by browser geometry, not claimed visually inspected.'}
    (dest/'observations.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2)+'\n')
    files=list(dest.glob('*'))+[R/'scripts/render-generation-evaluation-examples.py',R/'scripts/check-figure-group.mjs',R/'tests/test_generation_evaluation_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-012g-final.txt',P/'settings-012g.json']
    for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
    evidence=dict(status='passed',numericTests=15,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated figure harness; full article pages still pending.',files={str(f.relative_to(R)):sha(f) for f in files})
    (P/'checkpoint-012g-figures.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
    records={};patch=[];changes={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            p=P/'drafts-012g'/topic/(lang+'.mdx');before=p.read_text();anchor='<h2 id="theory">';assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(p.relative_to(R));records[name]=dict(before=sha(p),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[p]=after
    (P/'figure-insertion-012g.patch').write_text(''.join(patch))
    for p,s in changes.items():p.write_text(s)
    report.write_text(json.dumps(dict(status='passed',scope='Only twelve figure blocks inserted; exact blocks reverse to prior drafts.',files=records),ensure_ascii=False,indent=2)+'\n')
    print('Twelve figures inserted; prior draft bytes preserved; no production change.')
if __name__=='__main__':main()
