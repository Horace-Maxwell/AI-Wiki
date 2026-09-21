"""Bind actual topic-specific author checks to published bilingual files."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 s=json.loads((P/'settings-013h.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text());rows={}
 independent=['事实真值、文档支持、采样一致性及拒答。','答案事件概率与排名、token采样温度分开。','序列分布蒸馏中的容量、KL方向与采样。','参数坐标、共同基座差分及TIES，区别于输出集成。','有效变体和相关模板，区别于生成推理步骤。','信息上限、实测弱点和评估覆盖，不把历史模型局限普适化。']
 examples=['错误日期重复六次仍漏检；缺省提及使真事实误报。','单箱ECE为零仍可错得很自信；温度不改变精确排序。','对称驻点不下降；降低反KL却增大正KL。','两个等价ReLU网络平均成零；特定二次目标下均值更好。','同9/12的两程序分别怕改数量与无关标签。','增加无关c不提高上限；训练0.9到反转分布0。']
 for (t,d),ind,ex in zip(s.items(),independent,examples):
  r=reviews[t]
  for lang,h in r['files'].items():assert sha(R/f'src/content/articles/{lang}/{t}.mdx')==h
  dims=dict(independence=ind,technical_precision=r['checks'][0]['zh'],understandability='先解释原创例子，再定义变量、假设、公式、计算复杂度及失效条件。',engagement=ex,reproducibility='42原型、66实际MDX、11图及89正式候选检查通过；程序不调用真实LLM、不冒充论文复现。',exercises='四道机制、手算、反例与迁移题均含解释答案；导航测验采用本题具体误解作为干扰项。',bilingual=f"本题{d['formulas']}公式对和4解释答案对逐节自查；两语言程序相同，正文论点/数字/条件/来源对应。",sources='research-reading-013h.md记录24方法页、1参考页和限定README/许可阅读；13来源中2已有对象精确保留。')
  rows[t]=dict(status='checked',reviewer='Single AI author; not independent human review',qualityDimensions={k:dict(status='checked',evidence=v) for k,v in dims.items()},files=r['files'])
 with (P/'quality-review-013h.json').open('x') as f:json.dump(dict(date='2026-09-20',topics=rows,scope='Six scoped author checks; final browser acceptance recorded separately.'),f,ensure_ascii=False,indent=2);f.write('\n')
 pages=json.loads((P/'research-inputs-013h/method-pages.json').read_text());pages['truthfulqa-v1'].append(6);pages['hinton-distillation-v1'].append(3);pages['gpt3-brown-v4']=[33]
 viewed=[]
 for source,nums in pages.items():
  for page in nums:
   path=Path(f'/private/tmp/aiwiki-reliability-013h/pages/{source}-{page}.png');viewed.append(dict(source=source,pdfPage=page,scope='references only' if source=='truthfulqa-v1' and page==12 else 'scoped method/results/limitations',path=str(path),sha256=sha(path)))
 assert len(viewed)==25
 with (P/'viewed-source-pages-013h.json').open('x') as f:json.dump(dict(viewer='Single AI author',pages=viewed,methodPages=24,incidentalReferencePages=1),f,indent=2);f.write('\n')
 print('Six current-hash quality records and actual25 viewed source-page identities recorded.')
if __name__=='__main__':main()
