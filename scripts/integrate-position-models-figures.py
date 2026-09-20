"""One-shot 012h figure evidence binding and reversible insertion; no publication."""
from pathlib import Path
import difflib, hashlib, html, json, shutil, xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
CAPTIONS={'causal-masking': ('Absolute query positions select the correct cached keys; a mask cannot remove an unshifted residual shortcut.', 'query绝对位置决定可读的缓存key；掩码不能消除未移位残差中的捷径。'), 'positional-encoding': ('The position formula extends, while its fitted readout misses unseen positions; content changes the shift comparison.', '位置公式可以延伸，拟合读出却偏离未见位置；加入内容会改变平移比较。'), 'rotary-embeddings': ('Unit vectors can turn back toward one another; the complete sampled cosine shows why distance alone does not force decay.', '单位向量可以重新转向彼此；完整采样余弦说明距离本身不强制分数下降。'), 'relative-position': ('Signed offsets, query-dependent key terms and separate value terms expose three different parts of relation-aware attention.', '有符号偏移、依赖query的key项及独立value项，展示关系注意力的三种不同作用。'), 'encoder-only-models': ('Fixed attention changes the information available to a two-parameter readout; multiplying conditionals is a separate normalization question.', '固定注意力改变二参数读出的可用信息；条件概率相乘是另一项归一化问题。'), 'decoder-only-models': ('All sixteen probabilities normalize while the trained decoder retains a small fitting error; cached and full computation agree.', '十六项概率归一，但训练后的解码器仍有小拟合误差；缓存与完整计算一致。')}
def main():
    report=P/'figure-insertion-012h.json';assert not report.exists()
    old=json.loads((P/'checkpoint-012h-drafts.json').read_text())
    for name,digest in old['files'].items():assert sha(R/name)==digest,('Stale draft',name)
    source=Path('/private/tmp/aiwiki-012h-figures-reviewed');browser=json.loads((source/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
    dest=P/'figure-evidence-012h';shutil.copytree(source,dest)
    shutil.copytree('/private/tmp/aiwiki-012h-figures-initial',P/'figure-revisions-012h/browser-initial')
    observed={}
    for topic in CAPTIONS:
        observed[topic]={'screenshots':[str((dest/f'{topic}-{suffix}.png').relative_to(R)) for suffix in ('zh-390','en-1536')], 'method':'Single AI author actually viewed both final screenshots; checked bilingual labels, axes, visible numeric limits, unclipped text and preserved counterexamples. Other viewport variants checked by browser geometry, not claimed visually inspected.'}
    reuse=[]
    for topic,suffix in [('causal-masking','en-1536'),('causal-masking','zh-390'),('relative-position','zh-390'),('encoder-only-models','zh-390')]:
        initial=P/'figure-revisions-012h/browser-initial'/f'{topic}-{suffix}.png';final=dest/f'{topic}-{suffix}.png';assert initial.read_bytes()==final.read_bytes()
        reuse.append(dict(initial=str(initial.relative_to(R)),final=str(final.relative_to(R)),sha256=sha(final)))
    observed['captureMethod']={'newFinalCapturesActuallyViewed':8,'identicalPreviouslyViewedCaptures':reuse,'scope':'Twelve final visual states checked. Four reused only after exact screenshot-byte equality; the other eight final captures actually viewed.'}
    (dest/'observations.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2)+'\n')
    files=list(dest.glob('*'))+[R/'scripts/render-position-models-examples.py',R/'scripts/check-figure-group.mjs',R/'tests/test_position_models_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-012h-reviewed.txt',P/'settings-012h.json']
    for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
    evidence=dict(status='passed',numericTests=15,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated figure harness; full article pages still pending.',files={str(f.relative_to(R)):sha(f) for f in files})
    (P/'checkpoint-012h-figures.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
    records={};patch=[];changes={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            p=P/'drafts-012h'/topic/(lang+'.mdx');before=p.read_text();anchor='<h2 id="theory">';assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(p.relative_to(R));records[name]=dict(before=sha(p),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[p]=after
    (P/'figure-insertion-012h.patch').write_text(''.join(patch))
    for p,s in changes.items():p.write_text(s)
    report.write_text(json.dumps(dict(status='passed',scope='Only twelve figure blocks inserted; exact blocks reverse to prior drafts.',files=records),ensure_ascii=False,indent=2)+'\n')
    print('Twelve figures inserted; prior draft bytes preserved; no production change.')
if __name__=='__main__':main()
