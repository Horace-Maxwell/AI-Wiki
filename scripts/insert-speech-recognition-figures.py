"""One-time insertion of validated 011h figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'speech-recognition': ('The same two systems change rank under corpus pooling and sentence averaging. Empty-reference insertions and lost negation show why one score needs explicit conditions.', '相同两个系统在语料聚合和句平均下排名反转；空参考插入与丢失否定说明单个分数需要明确条件。'), 'hmm-speech': ('Three continuous-emission states admit ten segmentations of six frames. Posterior probabilities, log density and geometric duration represent different quantities.', '三个连续发射态对六帧有十种分段；状态后验概率、log密度与几何时长表示不同的量。'), 'ctc': ('Several frame paths contribute to the same output. Summed label probability can exceed the greedy path, while repeated labels require separating blanks.', '多条帧路径对同一输出贡献质量；汇总标签概率可超过greedy路径，重复标签则需要空白分隔。'), 'rnnt': ('Labels and blank move on separate axes. Target-conditioned edge posteriors count visits, and all accepted alignments retain the final blank.', '标签与blank沿不同轴前进；目标条件下的边后验累计访问量，所有接受对齐都保留末空白。'), 'whisper': ('Given Mel powers expose floor and scaling conventions. Time geometry and supplied decoder diagnostics illustrate boundaries without running a speech model; reset applies only after an attempt is selected and its segment retained.', '给定Mel功率揭示地板与尺度约定；时间几何和供给诊断用于解释边界，不运行语音模型。重置仅在尝试选中且片段保留后适用。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011h.json';patch=P/'figure-insertion-011h.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-011h/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==30 and not browser['errors']
    evidence=json.loads((P/'checkpoint-011h-figures.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011h'/topic/(lang+'.mdx');before=path.read_text();assert 'data-speech-recognition-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/audio/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-speech-recognition-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/audio/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/audio/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 10 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
