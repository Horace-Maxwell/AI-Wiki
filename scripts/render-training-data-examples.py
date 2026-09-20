"""Compute three 013a teaching figures from identical bilingual MDX programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pretraining_figures',R/'scripts/render-pretraining-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars,matrix=base.bi,base.plot,base.series,base.bars,base.matrix
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('compute-optimal-training','data-mixtures','data-deduplication')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013a/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original continuous budget, exact synthetic Bernoulli training, or seven-document pipeline; not large-model or corpus-scale replication.')
 r,n,p,b,g=d['result'],d['numbers'],d['plots'],d['bars'],d['grids']
 if topic=='compute-optimal-training':
  sizes=np.geomspace(10,160,65);losses=[m.loss(float(x),r['budget']/(6*float(x))) for x in sizes]
  p['budget']=plot(np.log2(sizes),[series('loss',losses,'Training loss','训练损失')],[3,8,2,2.7],bi('Log2 model-size units / fixed 60000 budget','log2模型规模单位 / 固定60000预算'),bi('Synthetic loss / D = 10000 divided by N','合成损失 / D=10000除以N'))
  keys=['unconstrained','memory_cap','data_cap','both_caps']
  b['models']=bars([bi('No upper caps','无上限'),bi('Model cap 20','模型上限20'),bi('Token cap 100','词元上限100'),bi('Both caps','两个上限')],[r[k]['n'] for k in keys],[0,100],bi('Optimal model-size units','最优模型规模单位'))
  b['lifetime']=bars([bi('Training','训练'),bi('Inference demand 500','推理需求500')],[r['lifetime']['500']['training'],r['lifetime']['500']['inference']],[0,60000],bi('Cost units / lifetime budget 60000','成本单位 / 生命周期预算60000'),[BLUE,ORANGE])
  n.update(optimal_n=r['unconstrained']['n'],optimal_d=r['unconstrained']['d'],unused=r['both_caps']['unspent'],lifetime_n=r['lifetime']['500']['n'])
 elif topic=='data-mixtures':
  q=r['at_q_point7']
  labels=[bi('Domain 1 / p = 0.9','域1 / p=0.9'),bi('Domain 2 / p = 0.5','域2 / p=0.5')]
  b['mean']=bars(labels,q['mean_excess'],[0,.3],bi('Mean excess loss / q = 0.7','平均超额损失 / q=0.7'),[BLUE,TEAL])
  b['clipped']=bars(labels,q['clipped_token_excess'],[0,.3],bi('Clip each token first / q = 0.7','先截断每个词元 / q=0.7'),[BLUE,TEAL])
  x=[v['step'] for v in r['raw']['trace']]
  p['prediction']=plot(x,[series('raw',[v['q'] for v in r['raw']['trace']],'Raw-loss weighting','原始损失调权',ORANGE),series('excess',[v['q'] for v in r['excess']['trace']],'Clipped-excess weighting','截断超额调权'),series('uniform',[r['uniform']['q']]*len(x),'Uniform optimum','均匀最优',TEAL)],[0,1000,.5,.8],bi('Proxy update / exact expectations','代理更新 / 精确期望'),bi('Shared probability of label one','共享的标签1概率'))
  n.update(raw_weight=r['raw']['average'][0],excess_weight=r['excess']['average'][0],raw_domain1=r['raw']['fresh_model']['losses'][0],raw_domain2=r['raw']['fresh_model']['losses'][1],excess_domain1=r['excess']['fresh_model']['losses'][0],excess_domain2=r['excess']['fresh_model']['losses'][1])
 else:
  ids=['a','b','c'];values=[[1. if a==b else r['similarities']['|'.join(sorted([a,b]))] for b in ids] for a in ids]
  g['similarity']=matrix(values,ids,ids,1,bi('Document IDs / columns','文档ID / 列'),bi('Exact unigram Jaccard / threshold 0.75','精确单词Jaccard / 阈值0.75'))
  x=np.linspace(0,1,41);prob=1-(1-x**6)**20
  p['candidates']=plot(x,[series('probability',prob,'Candidate probability','候选概率')],[0,1,0,1],bi('True set Jaccard / independent permutations','真实集合Jaccard / 独立排列'),bi('At least one matching band / 20 by 6','至少一段匹配 / 20段各6行'))
  b['groups']=bars([bi('Raw exact groups','原文精确组'),bi('Normalized exact groups','正规化精确组'),bi('Near-match components','近匹配连通组')],[len(r['exact']),len(r['normalized_exact']),len(r['clusters'])],[0,7],bi('Groups from seven teaching documents','七篇教学文档的组数'))
  n.update(proposed=len(r['candidates']),verified=len(r['verified']),missed=len(r['missed']),survivor_similarity=r['similarities']['c|valid'])
 return audio.drawing.drawing.clean(d)

PANELS={
'compute-optimal-training':(('Buy size or training?','买规模，还是买训练？'),('A declared synthetic loss surface; continuous teaching units. These are allocations, not measured language models.','指定的合成损失曲面、连续教学单位；展示资源分配，不是真实语言模型成绩。'),[('plot','budget','A fixed-budget valley','固定预算的谷底'),('bar','models','Caps move the optimum','上限移动最优点'),('bar','lifetime','Count inference as well','把推理也算进去')],[('optimal_n','Training-only optimal N','只算训练的最优N'),('optimal_d','Training-only optimal D','只算训练的最优D'),('unused','Unused with both upper caps','两个上限下的剩余预算'),('lifetime_n','Lifetime optimum N / I = 500','生命周期最优N / I=500')],('The token cap limits processed tokens, not automatically unique text. Lifetime cost is the illustrative 6ND + 2NI.','词元上限限制已处理词元，不自动等于独特文本；生命周期成本采用教学6ND+2NI。')),
'data-mixtures':(('Where does the max go?','max放在哪里？'),('Two exact Bernoulli domains share one logit. Known domain oracles stand in for a learned reference model.','两个精确伯努利域共用一个logit；已知域oracle替代学到的参考模型。'),[('bar','mean','Average the signed excess','先平均带符号差值'),('bar','clipped','Clip before averaging','先截断，再平均'),('plot','prediction','Track the shared prediction','追踪共享预测')],[('raw_weight','Raw score: mean weight on domain 1','原始分数：域1平均权重'),('excess_weight','Excess score: mean weight on domain 1','超额分数：域1平均权重'),('raw_domain1','Raw mix: fresh-model loss / domain 1','原混合：重训损失 / 域1'),('raw_domain2','Raw mix: fresh-model loss / domain 2','原混合：重训损失 / 域2'),('excess_domain1','Excess mix: fresh-model loss / domain 1','超额混合：重训损失 / 域1'),('excess_domain2','Excess mix: fresh-model loss / domain 2','超额混合：重训损失 / 域2')],('One domain improves and the other worsens. This scalar experiment does not establish transfer to a larger model.','一个域改善、另一个变差；标量实验不证明向更大模型迁移有效。')),
'data-deduplication':(('A chain can delete more','一条链，可能多删文档'),('Seven authored records. Similarity uses word sets; exact verification follows 120-permutation candidate generation.','七条原创记录，按词集合计算相似；120排列生成候选后，再精确验证。'),[('matrix','similarity','The endpoints do not match','两端没有直接匹配'),('plot','candidates','Candidates are probabilistic','候选具有随机性'),('bar','groups','The policy changes groups','策略改变组数')],[('proposed','Candidate pairs / this seed','候选对 / 本次种子'),('verified','Pairs passing exact threshold','通过精确阈值的对'),('missed','Missed pairs / exact all-pairs audit','漏检对 / 精确全对审计'),('survivor_similarity','Deleted c versus survivor valid','被删c与保留valid的相似度')],('A connected component joins A to C through B. Zero misses here is not a guarantee of recall on another corpus.','连通分量经B连接A和C；本例零漏检不保证另一语料的召回。'))}

def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的预算、数据权重和去重教学计算；非大模型或大语料复现。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Teaching computations of budgets, mixture weights and deduplication from the article programs; no large-model or corpus replication.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
  else:base.base.draw_matrix(c,key,d['grids'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
  outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,text in outputs.items():
   if path.exists():
    if path.read_text()!=text:raise ValueError('Preserve prior output: '+str(path))
   else:
    with path.open('x') as f:f.write(text)
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
