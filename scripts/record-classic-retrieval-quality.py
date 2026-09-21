"""Bind actual source-page identities and topic-specific author checks."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 s=json.loads((P/'settings-013i.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 scopes=['信息需求、候选生成、排序和标签，区别具体打分器。','位置索引和编号压缩，区别逻辑求值和相关性排序。','查询语言、全集与执行计划，区别TF打分。','声明BM25变体、饱和/长度/IDF，区别通用TF-IDF。','从词项向量构成排序系统，区别已有TF-IDF特征构造。']
 examples=['同义规则使维修召回提高，却伤害细胞周期需求。','同现不等于相邻；重复词产生两个短语起点。','括号使6结果变4，执行计划使8比较变4但结果不变。','b=0仍有饱和；5/8文档出现的词在两IDF约定下异号。','同词频异序仍并列；归一失去幅度，却不会补回词序。']
 for (t,d),scope,example in zip(s.items(),scopes,examples):
  r=reviews[t]
  for l,h in r['files'].items():assert sha(R/f'src/content/articles/{l}/{t}.mdx')==h
  dims=dict(independence=scope,technical_precision=r['checks'][0]['zh'],understandability='原创九记录提供同一可核算背景，各题定义、假设、单位、复杂度及算法独立。',engagement=example,reproducibility='35最终原型、55实际MDX、10图与75正式候选检查通过；源码内程序执行，图由demo的实际JSON语义生成。',exercises='四道理解、手算/推演、反例与迁移题均有解释答案；导航题干扰项具体。',bilingual=f"本题{d['formulas']}公式对与4答案对逐节核对；英文完整，代码和来源一致。",sources='13方法页图实看、6页IIR文字、5官方HTML限定段落及Pyserini README25行/许可9行；不是整书、完整许可或引擎复现。')
  rows[t]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files=r['files'])
 with (P/'quality-review-013i.json').open('x') as f:json.dump(dict(date='2026-09-20',scope='Five topic-specific author checks; full-page verification separately recorded.',topics=rows),f,ensure_ascii=False,indent=2);f.write('\n')
 pages={'iir-online-book':[43,48,78,133,134,158,159,193],'bm25-robertson-2009':[26,27,29,30,31]};viewed=[]
 for source,nums in pages.items():
  for page in nums:
   p=Path(f'/private/tmp/aiwiki-retrieval-013i/pages/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,path=str(p),sha256=sha(p)))
 with (P/'viewed-source-pages-013i.json').open('x') as f:json.dump(dict(viewer='Single AI author',methodPages=13,pages=viewed,additionalTextPages={'iir-online-book':[38,44,49,155,189,192]}),f,indent=2);f.write('\n')
 print('Five quality records and13 viewed source-page identities bound.')
if __name__=='__main__':main()
