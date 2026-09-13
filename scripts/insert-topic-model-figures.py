"""One-time insertion of validated 011b figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'topic-models': ('The pLSA example fits two word distributions, checks an E-step by hand and evaluates five separate target tokens. Training fit, prediction and human interpretation answer different questions.', 'pLSA例子拟合两个词分布，手算核对E步，再对另外五个目标词元评分。训练拟合、预测和人类解释回答不同问题。'), 'latent-dirichlet-allocation': ('LDA sampling must exclude the current token. The figure compares exact and sampled next-word probabilities, exposes incorrect parameter averaging and retains the chain’s non-monotone joint trace.', 'LDA采样必须排除当前词。图中比较精确与采样预测，展示错误的参数平均，并保留采样链不单调的联合概率轨迹。')}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011b.json';patch=P/'figure-insertion-011b.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011b'/topic/(lang+'.mdx');before=path.read_text();assert 'data-topic-model-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/nlp/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-topic-model-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 4 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
