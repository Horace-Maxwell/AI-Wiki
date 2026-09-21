"""Computed neural retrieval figures; explicit JSON normalization preserves integer-ID output semantics."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('dense-retrieval','bi-encoders','sparse-neural-retrieval','hybrid-search','cross-encoder-reranking')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013j/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(json.dumps(m.demo(),allow_nan=False)),numbers={},plots={},bars={},grids={},scope='Original bounded search, fusion and tiny training experiments; no public benchmark reproduction.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='dense-retrieval':
  labels=[bi('One cell','一个分区'),bi('Two cells','两个分区'),bi('Three cells','三个分区')]
  b['agreement']=bars(labels,[x['exact_overlap'] for x in r['probes']],[0,1],bi('Exact top-4 agreement','精确前4一致性'),[BLUE,TEAL,TEAL]);b['relevance']=bars(labels,[x['relevance_recall'] for x in r['probes']],[0,1],bi('Judged relevance recall','已判断相关性召回'),[ORANGE,ORANGE,ORANGE]);n.update(exact_relevance=r['exact_relevance_recall'])
 elif topic=='bi-encoders':
  b['loss']=bars([bi('Before training','训练前'),bi('After 400 steps','400步后')],[r['initial_loss'],r['final_loss']],[0,1.8],bi('Training set loss','训练集损失'),[ORANGE,TEAL]);b['gradient']=bars([bi('Marked negative','标为负例'),bi('Marked positive','标为正例')],[r['false_negative_gradient'][1],r['multi_positive_gradient'][1]],[-.4,.4],bi('Same passage / score gradient','同一段落 / 评分梯度'),[ORANGE,TEAL]);n.update(cache_error=r['cached_max_error'])
 elif topic=='sparse-neural-retrieval':
  labels=[bi('lambda = 0','λ = 0'),bi('lambda = 0.03','λ = 0.03'),bi('lambda = 0.3','λ = 0.3')]
  b['products']=bars(labels,[x['posting_products'] for x in r['runs']],[0,60],bi('Active products / all 27 pairs','全部27对 / 活跃乘积'),[BLUE,TEAL,ORANGE]);b['loss']=bars(labels,[x['rank_loss'] for x in r['runs']],[0,.4],bi('Ranking loss / no penalty added','排名损失 / 未加惩罚项'),[BLUE,TEAL,ORANGE]);n.update(proxy_a=r['counterexample']['proxy'][0],proxy_b=r['counterexample']['proxy'][1])
 elif topic=='hybrid-search':
  b['precision']=bars([bi('Ranker A','排名器A'),bi('Ranker B','排名器B'),bi('RRF / depth 5','RRF / 深度5')],r['precision_at4'],[0,1],bi('Precision at 4','前4精确率'),[BLUE,ORANGE,TEAL]);b['ceiling']=bars([bi('Pool coverage','候选覆盖'),bi('Returned top 4','返回前4')],[r['depths'][1]['candidate_recall'],r['depths'][1]['relevance_recall']],[0,1],bi('Input depth 3 / relevance recall','输入深度3 / 相关性召回'),[TEAL,ORANGE]);n.update(pool_size=r['depths'][1]['pool_size'])
 else:
  labels=[bi('Depth 1','深度1'),bi('Depth 2','深度2'),bi('Depth 6','深度6')]
  b['accuracy']=bars(labels,[x['top1_accuracy'] for x in r['depths']],[0,1],bi('Training top-1 accuracy','训练第一名准确率'),[ORANGE,TEAL,TEAL]);b['cost']=bars(labels,[x['pair_evaluations'] for x in r['depths']],[0,36],bi('Joint evaluations / six queries','六条查询 / 联合评分次数'),[BLUE,TEAL,ORANGE]);n.update(final_loss=r['final_loss'])
 return audio.drawing.drawing.clean(d)
PANELS={'dense-retrieval': (('Two recalls, two questions', '两种召回，两个问题'), ('Finding exact neighbors does not prove that the documents meet the need.', '找准精确邻居，不等于文档符合需求。'), [('bar', 'agreement', 'Recover the vector ranking', '恢复向量排名'), ('bar', 'relevance', 'Recover relevant documents', '找回相关文档')], [('exact_relevance', 'Exact search / relevance recall', '精确搜索 / 相关性召回')], ('Authored vectors; all probe runs also compare three centroids.', '人为设定向量；每次探查还要比较三个中心。')), 'bi-encoders': (('One label flips the gradient', '一个标签翻转梯度'), ('Independent encoders learn from the declared positive set.', '独立编码器按声明的正例集合学习。'), [('bar', 'loss', 'Fit the tiny training set', '拟合微型训练集'), ('bar', 'gradient', 'A relevant passage mislabeled', '相关段落被误标')], [('cache_error', 'Cached versus pairwise / max error', '缓存与逐对计算 / 最大误差')], ('Positive gradient pushes the score down under gradient descent.', '梯度下降中，正梯度会压低评分。')), 'sparse-neural-retrieval': (('Sparsity has a price', '稀疏化有代价'), ('Stronger regularization reduces active products in this training fixture.', '本训练小数据中，更强正则减少活跃乘积。'), [('bar', 'products', 'Count actual active products', '统计活跃乘积'), ('bar', 'loss', 'Inspect ranking loss too', '同时检查排名损失')], [('proxy_a', 'Repeated [2,0] / proxy', '重复[2,0] / 替代量'), ('proxy_b', 'Repeated [1,1] / proxy', '重复[1,1] / 替代量')], ('The proxy is smaller for [1,1], although it has more active coordinates.', '[1,1]替代量更小，却有更多活跃坐标。')), 'hybrid-search': (('A shared error gets two votes', '共同错误获得两票'), ('Fusion improves this fixture, yet ranks an irrelevant document highly.', '融合改善本例，却仍把无关文档排在前面。'), [('bar', 'precision', 'Fuse the retained lists', '融合保留列表'), ('bar', 'ceiling', 'Coverage is not ordering', '覆盖不等于排好序')], [('pool_size', 'Depth 3 / distinct candidates', '深度3 / 不同候选数')], ('The scores and relevance labels are authored, not benchmark results.', '分数与相关性标签均为设定，不是基准成绩。')), 'cross-encoder-reranking': (('The pool limits the judge', '候选池限制判断者'), ('Two reversed pairs collide in the bag-of-words first stage.', '两对关系倒置句在词袋初筛中发生碰撞。'), [('bar', 'accuracy', 'Rerank the training pairs', '重排训练文本对'), ('bar', 'cost', 'Pay for each joint pair', '为每对联合计算付费')], [('final_loss', 'Final weighted training loss', '最终加权训练损失')], ('This small MLP fits its training pairs; unseen language is not tested.', '小MLP拟合训练文本对；未测试未见语言。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创检索与微型训练计算；不是公共基准性能。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original search and tiny training computations; not public benchmark performance.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  else:shared.draw_bars(c,key,d['bars'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--production',action='store_true');a=p.parse_args()
 for topic in TOPICS:
  d=compute(topic,a.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
  outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,value in outputs.items():
   if path.exists():
    if path.read_text()!=value:raise ValueError('Preserve prior output: '+str(path))
   else:
    with path.open('x') as f:f.write(value)
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
