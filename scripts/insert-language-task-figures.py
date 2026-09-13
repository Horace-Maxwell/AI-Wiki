"""One-time insertion of validated 011a figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={
'semantic-role-labeling':('The highest individual score need not belong to the best compatible set. Blue bars mark jointly selected spans; marginals and the loss curve are computed by the article program.','单个候选得分最高，不意味着它属于最好的相容集合。蓝条表示联合选中的区间；边缘概率和损失曲线均由正文程序计算。'),
'coreference':('A best antecedent forest and a most probable grouping can disagree. The six possible forests, summed group probabilities and three split scores come from the supplied-mention example.','最优先行词连线与概率最大的分组可能不同。图中枚举六种连线，累加分组概率，并展示同一次拆分的三种评分；提及由例子预先给定。'),
'information-extraction':('The same acquisition tuple can carry a denial, a possibility or a quoted source. Keeping these qualifiers changes complete-record F1 from 4/11 to 10/11 on seven invented documents.','同一收购关系可以是否定、可能性或转述。对七份虚构文档，保留这些限定语后，完整记录F1从4/11变为10/11。'),
'relation-extraction':('Relation direction belongs to the label. Adding twenty correct OTHER cases raises accuracy from 1/4 to 21/24 while the two-family macro F1 remains 1/4.','关系方向属于标签的一部分。增加20个正确OTHER后，准确率从1/4升至21/24，两关系族的宏F1仍为1/4。'),
'sentiment-analysis':('Food can be good while service is bad. Separate positive and negative evidence keeps conflict distinct from neutrality; the rule-based example deliberately retains its negation and sarcasm failures.','食物好，不代表服务好。分开保留正负证据，才能区分冲突与中性；图中也保留局部规则在否定表达与讽刺例子上的错误。'),
'text-classification':('A selective classifier answers three of six tickets correctly and abstains on the rest. Its accepted-answer accuracy is 100%, but its coverage and all-ticket accuracy are both 50%.','选择性分类器答对六条工单中的三条，其余拒答。已接受答案准确率为100%，覆盖率和全部工单准确率却都只有50%。')}
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011a.json';patch=P/'figure-insertion-011a.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011a'/topic/(lang+'.mdx');before=path.read_text();assert 'data-language-task-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/nlp/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-language-task-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 12 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
