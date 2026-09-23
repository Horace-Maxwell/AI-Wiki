"""Bind five topic-specific author reviews and seven source-page identities."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 settings=json.loads((P/'settings-014d.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scopes=['推荐特征双塔联合训练/独立编码、缓存版本与训练分母，区别通用双编码检索。','有序上下文、有限阶与因果注意力、会话/购物篮界限，区别静态偏好。','偏好构造、三类替代目标与指标，区别评分模型架构。','四类身份新旧评估、元数据可用性及回退，区别单纯内容画像。','列表冗余、相关性与覆盖分母、配对和/平均，区别仅相关性排序。']
 examples=['更新元数据后旧缓存首项0、刷新后1；和估计无偏不证明log损失无偏。','相同末项下一预测不同；未见二阶后缀回退到一阶，禁止跨会话拼接。','全体加10不变顺序，但半平方误差从0.515升至42.181667。','双新组误差更小来自不同样本，不证明任务更简单；新用户属性缺失显著改变误差。','类别覆盖均0.75，一组却引入相关性0.35；调顺序不变无序配对指标。']
 for (topic,d),scope,example in zip(settings.items(),scopes,examples):
  review=reviews[topic]
  for lang,h in review['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==h
  dimensions=dict(independence=scope,technical_precision=review['checks'][0]['zh'],understandability='从可判断情形进入变量/假设/推导，具体说明程序输入、输出、成本和未实现范围。',engagement=example,reproducibility='41原型、61实际MDX、10图、71联合及81正式候选实际通过；训练指标/合成留出/原论文结果明确区分。',exercises='每题四项理解、手算、边界/反例、迁移练习均有解释答案，双语逐题对照。',bilingual=f"本题{d['formulas']}公式对、四问答对，代码/数字/引用一致；编号公式复制不替代逐节论证翻译检查。",sources='见source-evidence-014d.md：限定论文文本与七页实际图像；MMR版本括号歧义回到TIPSTER，ILS和/平均区分，CEUR失败改明示arXiv v1；三个GitHub只读选定README行与许可开头。')
  rows[topic]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dimensions.items()},files=review['files'])
 with (P/'quality-review-014d.json').open('x') as f:json.dump(dict(date='2026-09-23',scope='Five author checks; final pages separately verified.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 viewed=[]
 for source,page in [('two-tower-yi-2019',3),('bpr-2009',4),('lightfm-arxiv-2015-v1',2),('mmr-1998',1),('diversification-2005',3),('ranknet-overview-2010',3),('mmr-tipster-1998',2)]:
  path=Path(f'/private/tmp/aiwiki-recommendation-advanced-014d/pages/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,path=str(path),sha256=sha(path)))
 with (P/'viewed-source-pages-014d.json').open('x') as f:json.dump(dict(viewer='Single AI author',viewedPages=7,pages=viewed,additionalTextScope='See source-evidence-014d.md. Source images remain local research cache, not redistributed assets.'),f,indent=2);f.write('\n')
 print('Five topic quality records and seven actually viewed source pages bound.')
if __name__=='__main__':main()
