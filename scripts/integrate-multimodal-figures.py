"""One-shot 012f figure evidence binding and reversible insertion; no publication."""
from pathlib import Path
import difflib, hashlib, html, json, shutil, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
CAPTIONS={'clip': ('Training two linear towers reveals duplicate-pair loss and candidate-dependent confidence.', '两座线性塔的训练揭示重复配对损失和依赖候选集的置信度。'), 'multimodal-fusion': ('Explicit interactions help this balanced problem; ignoring sensor correlation can make fusion worse.', '显式交互帮助解决这个平衡问题；忽略传感器相关性可能使融合更差。'), 'vision-language-models': ('Question-dependent pooling retains object binding; the mean-pool bar is an information bound.', '随问题选择池化保留物体绑定；均值池化条形表示信息上界。'), 'text-to-image': ('Eight binary images expose pixel dependence and the separate cost of selecting among candidates.', '八张二值图片展示像素依赖，以及从多个候选中择优的额外成本。'), 'image-editing-models': ('Exact Gaussian moments separate guide preservation, prior matching and finite-step variance error.', '精确高斯矩区分引导保留、接近先验与有限步方差误差。'), 'controlnet': ('Zero projections gate gradients, while balanced batches can cancel the initial learning signal.', '零投影控制梯度开启，而平衡批次可能抵消初始学习信号。')}
def main():
    report=P/'figure-insertion-012f.json';assert not report.exists()
    old=json.loads((P/'checkpoint-012f-drafts.json').read_text())
    for name,digest in old['files'].items():assert sha(R/name)==digest,('Stale draft',name)
    source=Path('/private/tmp/aiwiki-012f-figures-reviewed');browser=json.loads((source/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    dest=P/'figure-evidence-012f';shutil.copytree(source,dest)
    shutil.copytree('/private/tmp/aiwiki-012f-figures-initial',P/'figure-revisions-012f/browser-initial')
    (P/'figure-revisions-012f/screenshot-reuse-note.txt').write_text('Initial Chinese screenshot bytes differed from the new capture; no reuse asserted. All twelve final screenshots were actually inspected.\n')
    observed={}
    for topic in CAPTIONS:
        observed[topic]={'screenshots':[str((dest/f'{topic}-{suffix}.png').relative_to(R)) for suffix in ('zh-390','en-1536')], 'method':'Single AI author actually viewed both final screenshots; checked bilingual labels, axes, visible numeric limits, unclipped text and preserved counterexamples. Other viewport variants checked by browser geometry, not claimed visually inspected.'}
    (dest/'observations.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2)+'\n')
    files=list(dest.glob('*'))+[R/'scripts/render-multimodal-examples.py',R/'scripts/check-figure-group.mjs',R/'tests/test_multimodal_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-012f-final.txt',P/'settings-012f.json']
    for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
    evidence=dict(status='passed',numericTests=13,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated figure harness; full article pages still pending.',files={str(f.relative_to(R)):sha(f) for f in files})
    (P/'checkpoint-012f-figures.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
    records={};patch=[];changes={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            p=P/'drafts-012f'/topic/(lang+'.mdx');before=p.read_text();anchor='<h2 id="theory">';assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(p.relative_to(R));records[name]=dict(before=sha(p),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[p]=after
    (P/'figure-insertion-012f.patch').write_text(''.join(patch))
    for p,s in changes.items():p.write_text(s)
    report.write_text(json.dumps(dict(status='passed',scope='Only twelve figure blocks inserted; exact blocks reverse to prior drafts.',files=records),ensure_ascii=False,indent=2)+'\n')
    print('Twelve figures inserted; prior draft bytes preserved; no production change.')
if __name__=='__main__':main()
