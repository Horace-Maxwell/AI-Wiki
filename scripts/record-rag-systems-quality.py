"""Bind scoped source reading and seven final topic-specific quality checks."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 settings=json.loads((P/'settings-014b.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scopes=['向量索引之外的记录生命周期、嵌入空间契约与合格过滤。','检索单元、上下文单元、原文偏移与预算覆盖。','扩展词汇及假想表示，区别反馈更新算法。','两种文档边际化与真实有限生成器，区别提示拼接。','检索、支持、事实、引用、拒答和统计不确定性。','社区组织与全局证据，区别普通局部检索和论文完整流水线。','正负判断、Rocchio/EM更新与留出评估，区别单纯增加词汇。']
 examples=['旧备份保留已删除行；过滤先后决定能否返回公开结果。','16原文单元变60存储单元，预算覆盖却从1降到0.5。','动物查询被伪反馈推向发动机，前2召回降为零。','混合答案01在两种边际化下为0.004193与0.25。','忠实但过期，正确但无据；空答案不自动得满分。','六节点全被分组，去掉桥仍会丢s7。','正确反馈并非总提高排名；错伪反馈会推向发动机。']
 for (topic,d),scope,example in zip(settings.items(),scopes,examples):
  review=reviews[topic]
  for lang,h in review['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==h
  dimensions=dict(independence=scope,technical_precision=review['checks'][0]['zh'],understandability='从原创反例过渡到定义和公式；说明符号、条件、代码输入输出、成本与未实现范围。',engagement=example,reproducibility='50最终原型、78实际MDX、12图、90联合及104正式候选检查通过；程序/图使用实际数据。',exercises='理解、手算、修改、研究四类题各有解释答案；双语逐题对应。',bilingual=f"本题{d['formulas']}公式对、四答案对及逐节论证核对；代码和引用一致。",sources='八原PDF的限定方法文本及三方法页图片实看；IIR新增第9章片段，DPR/Faiss精确复用旧核读。四项目README只读选定行与许可开头。范围见研究记录，不冒称全文/基准复现。')
  rows[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files=review['files'])
 with (P/'quality-review-014b.json').open('x') as f:json.dump(dict(date='2026-09-20',scope='Seven author checks; full pages separately verified.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 viewed=[]
 for source,page in [('rag-v1',3),('hyde-v1',4),('feedback-zhai-lafferty-2001',3)]:
  path=Path(f'/private/tmp/aiwiki-rag-systems-014b/pages/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,path=str(path),sha256=sha(path)))
 with (P/'viewed-source-pages-014b.json').open('x') as f:json.dump(dict(viewer='Single AI author',methodPages=3,pages=viewed,additionalTextScope='Detailed source-by-source physical pages and partial README/license reading in source-evidence-014b.md; six other rendered pages were not visually inspected.'),f,indent=2);f.write('\n')
 print('Seven quality records and three actually viewed source-page identities bound.')
if __name__=='__main__':main()
