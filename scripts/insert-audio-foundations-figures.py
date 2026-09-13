"""One-time insertion of validated 011g figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'audio-signals': ('Two opposite channels average to zero despite nonzero RMS. DC changes RMS; the signed PCM16 positive endpoint clips. All values use explicit digital units.', '两个反相信号虽各有RMS，平均后却为零。直流改变RMS，有符号PCM16正端点需要截断；各量使用明确数字单位。'), 'sampling-aliasing': ('High and low cosines share samples. A finite low-pass filter suppresses the component that would fold during decimation, with residual error and causal delay explicitly shown.', '高低频余弦可共享样本。有限低通在抽取前抑制将要折叠的分量，同时明确残留误差与因果延迟。'), 'stft': ('The complex STFT retains local frequency and phase; its inverse needs nonzero window coverage. Padding makes frequency samples denser while preserving the original FFT bins and observation duration.', '复STFT保留局部频率与相位，逆变换需要非零窗覆盖。补零使频点更密，保留原FFT频点，观察时长不变。'), 'mel-spectrograms': ('Mel conventions yield different frequency boundaries. Area-normalized pooling can erase a supported change in the spectrum, so all pooled bands still do not identify one unique input.', '不同Mel约定给出不同频率边界。面积归一化池化可抹去受支持频点的变化，因此保留全部滤带仍不能唯一识别输入。'), 'mfcc': ('An orthonormal DCT preserves log-Mel values only when enough coefficients and invertible weights remain. Truncation, floors and zero lifter weights expose distinct losses.', '正交DCT只有保留足够系数且权重可逆时才保留log-Mel值；截断、地板与零lifter权重分别暴露不同损失。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011g.json';patch=P/'figure-insertion-011g.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figures-011g/browser-final.json').read_text());assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011g'/topic/(lang+'.mdx');before=path.read_text();assert 'data-audio-foundations-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/audio/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-audio-foundations-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/audio/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/audio/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 10 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
