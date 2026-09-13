"""One-time insertion of validated 012a figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
CAPTIONS={'pixelcnn': ('Computed masks, reachable pixels, training losses and exact image probabilities reveal the difference between past and visible inputs.', '实际掩码、可达像素、训练损失与精确图像概率，展示过去输入和可见输入的区别。'), 'variational-autoencoders': ('Compare the exact bound, marginal likelihood, posterior densities and one sampled estimate in the six-parameter Gaussian VAE.', '在六参数高斯VAE中比较精确界、边缘似然、后验密度与一次采样估计。'), 'elbo': ('Exact discrete and Gaussian examples compare the bound, posterior gap and sampled values that can cross the evidence.', '精确离散与高斯例子比较下界、后验差距及可能越过证据的采样值。'), 'reparameterization': ('Calculated gradient variances and a discrete counterexample distinguish pathwise derivatives, score estimates and biased baselines.', '实际计算的梯度方差与离散反例，区分路径导数、得分估计和有偏基线。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-012a.json';patch=P/'figure-insertion-012a.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-012a/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    evidence=json.loads((P/'checkpoint-012a-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-012a'/topic/(lang+'.mdx');before=path.read_text();assert 'data-generative-figure' not in before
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
