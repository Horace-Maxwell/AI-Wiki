"""One-time insertion of validated 012c figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
CAPTIONS={
 'normalizing-flows': ('Computed densities, generating derivatives and two-preimage correction accompany an independently checked sample fit.', '计算密度、生成导数及双原像修正，配合独立核对的样本拟合。'),
 'realnvp': ('Affine coupling and numerical inversion remain correct while this fitted model worsens held-out likelihood.', '仿射耦合与数值求逆正确，这个拟合模型的留出似然却变差。'),
 'stylegan': ('Style-routing differences, noise after truncation and a demodulation counterexample separate three computational effects.', '风格路径差值、截断后的噪声与解调反例，区分三种计算影响。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-012c.json';patch=P/'figure-insertion-012c.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-012c/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    evidence=json.loads((P/'checkpoint-012c-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-012c'/topic/(lang+'.mdx');before=path.read_text();assert 'data-generative-figure' not in before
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
    print('Inserted 6 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
