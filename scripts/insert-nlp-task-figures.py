"""One-time insertion of validated 011d figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={
 'text-summarization':('The sentence-graph example selects opening and repair information but omits the visit restriction. Deleting a negation still earns unigram F1 of 12/13; overlap cannot certify source faithfulness.','句图例子选中开放和维修信息，却遗漏参观限制。删去否定词仍得unigram F1的12/13，词重合不能证明源文忠实性。'),
 'question-answering':('A repeated-name distractor outranks the supporting fact. Increasing retrieval depth improves this tiny example’s support recall while answered-only accuracy stays constant; returned evidence retains its source interval.','重复名称的干扰文档排在支持事实之前。增加检索深度改善了这个小例子的支持召回，已回答准确率却不变；返回证据保留源文区间。'),
 'reading-comprehension':('Given manual endpoint scores, the legal-span distribution excludes impossible intervals and includes NULL. Separate examples show exact character evidence and why best-span abstention differs from comparing combined span mass.','给定手工端点分数，合法区间分布排除非法区间并加入NULL。独立例子展示精确字符证据，以及最佳区间拒答为何不同于比较区间汇总质量。'),
 'natural-language-inference':('Explicit logical forms are evaluated over 256 finite worlds. Inclusion, converse, relation reversal and existence use different premises; supporting and refuting models explain the label, without automatically parsing natural language.','显式逻辑式在256个有限世界上求值。包含、逆命题、关系反转和存在性各用不同前提；支持与反驳模型解释标签，没有自动解析自然语言。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011d.json';patch=P/'figure-insertion-011d.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figures-011d/browser-final.json').read_text());assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011d'/topic/(lang+'.mdx');before=path.read_text();assert 'data-nlp-task-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/nlp/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-nlp-task-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 8 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
