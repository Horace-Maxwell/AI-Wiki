"""One-time insertion of validated 011l figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'text-to-speech': ('Duration training and rounding change the frame count; equally concentrated attention can follow the wrong order.', '时长训练和舍入改变帧数；同样集中的注意力也可能按错误顺序前进。'), 'vocoder': ('Computed source-filter signals, squared-window inversion and magnitude fitting distinguish consistent spectra from recovery of the original waveform.', '实际源—滤波器信号、平方窗逆变换与幅度拟合，区分频谱一致性和原波形恢复。'), 'wavenet': ('Quantization, an actual input-perturbation matrix, training likelihood and sequential samples expose the strict-past model and its teaching limits.', '量化、实际输入扰动矩阵、训练似然与逐点采样，展示严格基于过去的模型及其教学边界。'), 'tacotron': ('Seven targets become eight padded frames; learned attention and teacher-versus-predicted feedback reveal the grouped decoder computation.', '七个目标填成八帧；学习所得注意力与真实/预测反馈对照，展示分组解码的实际计算。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011l.json';patch=P/'figure-insertion-011l.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-011l/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    evidence=json.loads((P/'checkpoint-011l-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011l'/topic/(lang+'.mdx');before=path.read_text();assert 'data-tts-vocoders-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/audio/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-tts-vocoders-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/audio/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/audio/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 8 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
