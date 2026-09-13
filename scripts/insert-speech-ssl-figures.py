"""One-time insertion of validated 011i figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'wav2vec': ('Soft probability perplexity and hard argmax usage can disagree. Supplied-vector loss, span overlap and convolution timing answer separate questions; none is a recognition score.', '软概率perplexity与硬argmax使用可能不同。供给向量损失、跨度重叠和卷积时间分别回答不同问题，都不是识别成绩。'), 'hubert': ('A fixed offline teacher supplies cluster IDs. The small student reduces prediction loss without changing the next partition; consistent labels and a useful speech representation remain different questions.', '固定离线教师提供簇ID。小学生模型降低预测损失，下一轮划分却不变；标签一致与语音表示有用仍是不同问题。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011i.json';patch=P/'figure-insertion-011i.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-011i/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==12 and not browser['errors']
    evidence=json.loads((P/'checkpoint-011i-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011i'/topic/(lang+'.mdx');before=path.read_text();assert 'data-speech-ssl-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/audio/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-speech-ssl-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/audio/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/audio/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 4 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
