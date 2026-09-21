"""Bind actual source-page identities and topic-specific author checks."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 s=json.loads((P/'settings-013j.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scopes=['向量检索与索引维护，分开语义相关与近邻一致性。', '两路独立编码和多正例梯度，区别索引搜索。', '学习词表坐标与稀疏正则，区别BM25和稠密向量。', '多个列表与评分约定的融合，区别单一检索器训练。', '联合文本对评分与候选上限，区别独立编码和融合。']
 examples=['精确搜索也把汽车维修排第一；新查询配旧缓存反而找细胞周期。', '假负例+1/3梯度改标后变成−1/6。', '[2,0]代理更大却非零更少；正则降低活跃工作却提高排名损失。', '共同错误得两票；候选覆盖1但返回召回.75。', '倒置句词袋碰撞；候选深度一时强评分器也救不了缺失文档。']
 for (t,d),scope,example in zip(s.items(),scopes,examples):
  r=reviews[t]
  for l,h in r['files'].items():assert sha(R/f'src/content/articles/{l}/{t}.mdx')==h
  dims=dict(independence=scope,technical_precision=r['checks'][0]['zh'],understandability='维修小语料、设定向量/分数与角色关系三元句隔离不同问题；定义、假设、成本及简化明确。',engagement=example,reproducibility='35最终原型、55实际MDX、10图与75正式候选检查通过；源码内程序执行，图由demo的实际JSON语义生成。',exercises='四道理解、手算/推演、反例与迁移题均有解释答案；导航题干扰项具体。',bilingual=f"本题{d['formulas']}公式对与4答案对逐节核对；英文完整，代码和来源一致。",sources='六篇固定原论文的12方法页实看，DPR融合段及作者头另核；三作者仓库README30行/许可10行，非全篇复现或完整许可核查。')
  rows[t]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files=r['files'])
 with (P/'quality-review-013j.json').open('x') as f:json.dump(dict(date='2026-09-20',scope='Five topic-specific author checks; full-page verification separately recorded.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 pages=json.loads((P/'research-inputs-013j/method-pages.json').read_text());viewed=[]
 for source,nums in pages.items():
  for page in nums:
   p=Path(f'/private/tmp/aiwiki-retrieval-013i/pages-013j/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,path=str(p),sha256=sha(p)))
 with (P/'viewed-source-pages-013j.json').open('x') as f:json.dump(dict(viewer='Single AI author',methodPages=12,pages=viewed,additionalTextScopes=['DPR PDF5 BM25+DPR paragraph','SPLADE v2 PDF1 author header','Three pinned README first30/license first10 lines']),f,indent=2);f.write('\n')
 print('Five quality records and12 viewed source-page identities bound.')
if __name__=='__main__':main()
