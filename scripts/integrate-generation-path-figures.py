"""One-shot 012e figure evidence binding and reversible insertion; no publication."""
from pathlib import Path
import difflib, hashlib, html, json, shutil, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
CAPTIONS={
'classifier-free-guidance':('A fixed-time density calculation shows how guidance moves and narrows probability mass.','固定时间的密度计算展示引导如何移动概率质量并收窄分布。'),
'latent-diffusion':('PCA reconstruction and latent scaling expose the codec error that a perfect sampler cannot remove.','PCA重建和潜空间缩放揭示完美采样器仍无法消除的编解码误差。'),
'diffusion-transformers':('Readout learning and token-pair counts separate this small training experiment from full DiT training.','读出学习和token配对数量，区分这个小训练实验与完整DiT训练。'),
'flow-matching':('Exact and interpolated velocity fields separate solver error from time-representation error.','精确速度场与插值速度场，区分求解误差和时间表示误差。'),
'rectified-flow':('Coupling costs, Euler errors and output variance show what reflow changes in this Gaussian construction.','耦合成本、Euler误差和输出方差展示reflow在这个高斯构造中改变了什么。'),
'consistency-models':('Teacher discretization and starting priors can change the result despite nearly zero consistency loss.','一致性损失接近零时，教师离散化和起点先验仍能改变结果。')}
def main():
    report=P/'figure-insertion-012e.json';assert not report.exists()
    old=json.loads((P/'checkpoint-012e-drafts.json').read_text())
    for name,digest in old['files'].items():assert sha(R/name)==digest,('Stale draft',name)
    source=Path('/private/tmp/aiwiki-012e-figures-reviewed');browser=json.loads((source/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    dest=P/'figure-evidence-012e';shutil.copytree(source,dest)
    shutil.copytree('/private/tmp/aiwiki-012e-figures-initial',P/'figure-revisions-012e/browser-initial')
    observed={}
    for topic in CAPTIONS:
        observed[topic]={'screenshots':[str((dest/f'{topic}-{suffix}.png').relative_to(R)) for suffix in ('zh-390','en-1536')], 'method':'Single AI author actually viewed both final screenshots; checked bilingual labels, axes, visible numeric limits, unclipped text and preserved counterexamples. Other viewport variants checked by browser geometry, not claimed visually inspected.'}
    (dest/'observations.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2)+'\n')
    files=list(dest.glob('*'))+[R/'scripts/render-generation-paths-examples.py',R/'scripts/check-figure-group.mjs',R/'tests/test_generation_path_figures.py',P/'figure-tests-012e-reviewed.txt',P/'settings-012e.json']
    for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
    evidence=dict(status='passed',numericTests=11,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated figure harness; full article pages still pending.',files={str(f.relative_to(R)):sha(f) for f in files})
    (P/'checkpoint-012e-figures.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
    records={};patch=[];changes={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            p=P/'drafts-012e'/topic/(lang+'.mdx');before=p.read_text();anchor='<h2 id="theory">';assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(p.relative_to(R));records[name]=dict(before=sha(p),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[p]=after
    (P/'figure-insertion-012e.patch').write_text(''.join(patch))
    for p,s in changes.items():p.write_text(s)
    report.write_text(json.dumps(dict(status='passed',scope='Only twelve figure blocks inserted; exact blocks reverse to prior drafts.',files=records),ensure_ascii=False,indent=2)+'\n')
    print('Twelve figures inserted; prior draft bytes preserved; no production change.')
if __name__=='__main__':main()
