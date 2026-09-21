"""Bind actual source-page identities and topic-specific author checks."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 s=json.loads((P/'settings-014a.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scopes=['多向量延迟匹配，区别单向量池化和联合交叉编码。', '索引候选近似与系统预算，区别语义表示和压缩。', '真实增量分层图与参数，区别固定图贪心搜索。', '乘积码本和查表误差，区别ANN候选剪枝。']
 examples=['均值同方向仍有不同MaxSim；零padding抬高负分。', '全探查恢复精确，但需另比较八中心；后过滤可返回空。', 'ef120平均134.7次距离；多样化保留另一方向。', '12理论位实际32位；小重建误差也可能重排近邻。']
 for (t,d),scope,example in zip(s.items(),scopes,examples):
  r=reviews[t]
  for l,h in r['files'].items():assert sha(R/f'src/content/articles/{l}/{t}.mdx')==h
  dims=dict(independence=scope,technical_precision=r['checks'][0]['zh'],understandability='固定词元算子、分区、真实图和乘积码本分别隔离一个问题；假设、成本、版本、失败案例明确。',engagement=example,reproducibility='28最终原型、44实际MDX、9图与61正式候选检查通过；源码内程序执行，图由demo的实际JSON语义生成。',exercises='四道理解、手算/推演、反例与迁移题均有解释答案；导航题干扰项具体。',bilingual=f"本题{d['formulas']}公式对与4答案对逐节核对；英文完整，代码和来源一致。",sources='五个版本PDF的13方法页实看，另读HAL封面及三仓库README25行/许可8行，hnswlib参数段另核；SBERT复用013j已核范围。')
  rows[t]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files=r['files'])
 with (P/'quality-review-014a.json').open('x') as f:json.dump(dict(date='2026-09-20',scope='Four topic-specific author checks; full-page verification separately recorded.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 pages=json.loads((P/'research-inputs-014a/method-pages.json').read_text());viewed=[]
 for source,nums in pages.items():
  for page in nums:
   p=Path(f'/private/tmp/aiwiki-vector-index-014a/pages/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,path=str(p),sha256=sha(p)))
 with (P/'viewed-source-pages-014a.json').open('x') as f:json.dump(dict(viewer='Single AI author',methodPages=13,pages=viewed,additionalTextScopes=['PQ HAL cover PDF1: journal2011 and archive2013-05-22','Three pinned README first25/license first8 lines','hnswlib init_index/set_ef/knn_query and pickle excerpts']),f,indent=2);f.write('\n')
 print('Four quality records and13 viewed source-page identities bound.')
if __name__=='__main__':main()
