"""One-time insertion of validated 011e figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'dialogue-systems': ('With two possible goals, another question can be worth asking even at 90% confidence: a conflicting reply permits handoff. Supplied observations, signed utility and state accuracy are distinct quantities.', '两个候选目标下，即使已有九成把握，追问仍可能划算：冲突回答后可转人工。给定观察、有符号效用及状态准确率是不同的量。'), 'semantic-parsing': ('Three programs agree on world A, so a correct answer cannot identify the intended rule. World B supplies distinguishing training evidence; choosing a program still differs from adding probabilities for the same answer.', '三个程序在世界A中答得一样，正确答案无法识别预期规则。世界B提供能区分规则的训练证据；选最佳程序仍不同于汇总同一答案的概率。'), 'multilingual-nlp': ('A known rotation aligns invented vectors, but one seed cannot identify a unique orthogonal map. Separate sampling and score examples expose corpus and language weighting choices.', '已知旋转对齐虚构向量，但一个种子不足以识别唯一正交映射。独立采样与分数例子展示语料和语言的权重选择。'), 'low-resource-languages': ('A supplied source prior helps the common group and hurts the rare group in this invented task. Contrary labels can first increase posterior variance; a stronger wrong prior resists correction.', '这个虚构任务中，给定源先验帮助常见群体，却伤害稀少群体。相反标签可能先增加后验方差；更强的错误先验更难纠正。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011e.json';patch=P/'figure-insertion-011e.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figures-011e/browser-final.json').read_text());assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011e'/topic/(lang+'.mdx');before=path.read_text();assert 'data-dialogue-transfer-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/nlp/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-dialogue-transfer-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 8 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
