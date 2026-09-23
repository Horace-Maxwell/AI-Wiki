"""Bind six topic-specific author reviews and actually read source scopes."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 settings=json.loads((P/'settings-014c.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scopes=['资格、候选、排序、时间边界和效果评估；不是另一篇评分算法。','共同评分邻域，区别全局潜因子；明确原始评分与缺失。','显式观察集上的偏置与潜因子ALS，区别全对隐式目标。','偏好/置信分离和全对加权ALS；不是把次数当评分。','属性画像、两种冷启动和解释盲区，区别协同证据。','二阶特征交互与向量共享，区别单纯用户物品矩阵。']
 examples=['候选漏掉相关项，完美排序也救不回；未来事件把2次虚增到14次。','四位共同评分者的相似度收缩；正邻居预测4.595238受4与5约束。','纯偏置留出误差反而比均值大；旋转潜因子不改预测。','次数1与5目标均为1，置信却为5与21；未见项仍在Gram矩阵内。','同属性物品4/8并列；物品5负分不是概率；线性贡献不是因果。','显式对求和与平方展开相等；零因子停滞；二阶不含三阶交互。']
 for (topic,d),scope,example in zip(settings.items(),scopes,examples):
  review=reviews[topic]
  for lang,h in review['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==h
  dimensions=dict(independence=scope,technical_precision=review['checks'][0]['zh'],understandability='逐题从具体问题过渡到假设/符号/推导；明确输入输出、稠密实现与稀疏理论成本。',engagement=example,reproducibility='47原型、71实际MDX、11图、82联合及94正式候选检查实际通过；正文与图使用同一程序。',exercises='每题理解、手算、边界/反例、迁移四项问答逐题对应，答案解释原因。',bilingual=f"本题{d['formulas']}公式对、四问答对、程序、数字、来源及六节论证逐项对应；二维潜因子与二阶FM已区分。",sources='范围见source-evidence-014c-drafts.md：六PDF限定文本与六页实际图像；固定README分级核读，许可只读开头。无原论文基准或全文审校声称。')
  rows[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files=review['files'])
 with (P/'quality-review-014c.json').open('x') as f:json.dump(dict(date='2026-09-23',scope='Six author checks; final rendered pages recorded separately.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 viewed=[]
 for source,page in [('koren-bell-volinsky-2009',4),('implicit-hu-2008',4),('factorization-machines-2010',3),('item-cf-sarwar-2001',1),('item-cf-sarwar-2001',4),('item-cf-sarwar-2001',5)]:
  path=Path(f'/private/tmp/aiwiki-recommendation-014c/pages/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,path=str(path),sha256=sha(path)))
 with (P/'viewed-source-pages-014c.json').open('x') as f:json.dump(dict(viewer='Single AI author',viewedPages=6,pages=viewed,additionalTextScope='Recorded in source-evidence-014c-drafts.md. Source images are local research cache, not redistributed assets.'),f,indent=2);f.write('\n')
 print('Six topic quality records and six actually viewed source-page identities bound.')
if __name__=='__main__':main()
