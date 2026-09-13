"""One-time insertion of validated 011k figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'speech-enhancement': ('Magnitude, power and plug-in Wiener gains lead to different waveforms. The same scale exposes stale noise calibration; a clipped gain cannot repair the cancellation example.', '幅度、功率相减与代入Wiener产生不同波形；同一标尺显出旧噪声校准的失效，裁剪增益也修复不了相干抵消。'), 'source-separation': ('The small model fits one synthetic mixture. Whole-clip and block-wise assignments score different requirements; signed oracle masks expose limits hidden by positive ratios.', '小模型拟合一个合成混合物；整段与逐块指派评测不同要求，有符号理想掩码则揭示非负比例隐藏的限制。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011k.json';patch=P/'figure-insertion-011k.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-011k/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==12 and not browser['errors']
    evidence=json.loads((P/'checkpoint-011k-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011k'/topic/(lang+'.mdx');before=path.read_text();assert 'data-enhancement-separation-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/audio/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-enhancement-separation-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/audio/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/audio/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 4 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
