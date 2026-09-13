"""One-time insertion of validated 012b figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
CAPTIONS={
 'vqvae': ('Computed code assignments, hard and surrogate gradients, reconstruction and code priors in a seven-parameter VQ model.', '七参数VQ模型的实际码分配、硬梯度与替代梯度、重建误差及码先验。'),
 'gans': ('Optimal discriminator and JS calculations accompany the actual mean and variance trajectory of a five-parameter GAN.', '最优判别器与JS计算，配合五参数GAN实际训练中的均值和方差轨迹。'),
 'gan-training': ('Exact game trajectories use equal phase-axis units; logit gradients and finite-mode coverage expose separate training failures.', '精确博弈轨迹采用等单位相图；logit梯度与有限模式覆盖展示不同训练失效。'),
 'wgan': ('Exact transport and a dual certificate are compared with soft-penalty scores and a lagging linear critic.', '对照精确运输与对偶证书、软惩罚评分及滞后线性critic。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-012b.json';patch=P/'figure-insertion-012b.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-012b/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    evidence=json.loads((P/'checkpoint-012b-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-012b'/topic/(lang+'.mdx');before=path.read_text();assert 'data-generative-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/generative/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 8 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
