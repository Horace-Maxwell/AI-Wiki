"""One-time insertion of validated 011j figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'speaker-recognition': ('Equal-error and minimum-cost operating points answer different questions. Channel weights and Gaussian scores are supplied teaching calculations, not measured recognition accuracy.', '等错误率与最低成本操作点回答不同问题。通道权重和高斯评分来自给定条件的教学计算，不代表实测识别精度。'), 'speaker-diarization': ('Time intervals determine the overlap matrix and global speaker mapping. Different collar and overlap policies change the scoring denominator; these bars compare protocols, not models.', '时间区间决定交叠矩阵与全局说话人映射。边界容忍及重叠策略会改变评分分母；图中比较的是协议，不是模型。'), 'voice-activity-detection': ('A speech endpoint precedes the decision confirming it. The energy example deliberately keeps the wrong sound, showing why energy alone cannot determine whether someone is speaking.', '语音终点早于确认终点的决定。能量反例刻意保留错误声音，说明单靠能量不能判断是否有人说话。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011j.json';patch=P/'figure-insertion-011j.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-011j/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    evidence=json.loads((P/'checkpoint-011j-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011j'/topic/(lang+'.mdx');before=path.read_text();assert 'data-speaker-vad-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/audio/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-speaker-vad-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/audio/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/audio/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 6 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
