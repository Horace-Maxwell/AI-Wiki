"""Compute six original recommendation figures from identical bilingual MDX programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('recommendation_drawing_base',R/'scripts/render-vector-index-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,bars=base.bi,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('recommendation-systems','collaborative-filtering','matrix-factorization-recsys','implicit-feedback','content-based-recommendation','factorization-machines')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014c/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(json.dumps(m.demo(),allow_nan=False)),numbers={},plots={},bars={},grids={},scope='Original synthetic recommendation computations; not public benchmark or online benefit.')
 r,n,b=d['result'],d['numbers'],d['bars']
 if topic=='recommendation-systems':
  labels=[bi('Popular','热门'),bi('Narrow pool','窄候选'),bi('Wider pool','宽候选')]
  b['candidate']=bars(labels,[x['candidate_recall'] for x in r['rows']],[0,1],bi('Candidate recall','候选召回'),[BLUE,ORANGE,TEAL]);b['ranked']=bars(labels,[x['recall_at_2'] for x in r['rows']],[0,1],bi('Recall at 2','前2召回'),[BLUE,ORANGE,TEAL]);n.update(past=r['honest_count'],leaky=r['future_leaky_count'])
 elif topic=='collaborative-filtering':
  labels=[bi('Item 0','物品0'),bi('Item 1','物品1')]
  b['raw']=bars(labels,r['raw_similarities'][:2],[0,1],bi('Adjusted cosine','调整余弦'),[BLUE,TEAL]);b['shrunk']=bars(labels,r['prediction']['weights'],[0,1],bi('Support-shrunk weight','按支持数收缩的权重'),[BLUE,TEAL]);n.update(prediction=r['prediction']['value'],fallback=r['user_mean'])
 elif topic=='matrix-factorization-recsys':
  b['rmse']=bars([bi('Mean','均值'),bi('Biases','偏置'),bi('Rank two','二维潜因子')],r['test_rmse'],[0,.45],bi('Synthetic held-out RMSE','合成留出RMSE'),[ORANGE,BLUE,TEAL]);b['loss']=bars([bi('Initial','初始'),bi('After ALS','ALS之后')],[r['history'][0],r['history'][-1]],[0,18],bi('Regularized training objective','正则化训练目标'),[ORANGE,TEAL]);n.update(train=r['train_count'],test=r['test_count'])
 elif topic=='implicit-feedback':
  b['preference']=bars([bi('Count 0','次数0'),bi('Count 1','次数1'),bi('Count 5','次数5')],[r['preference'][0][2],r['preference'][1][2],r['preference'][0][0]],[0,1],bi('Binary target','二值目标'),[ORANGE,BLUE,TEAL]);b['confidence']=bars([bi('Count 0','次数0'),bi('Count 1','次数1'),bi('Count 5','次数5')],[r['confidence'][0][2],r['confidence'][1][2],r['confidence'][0][0]],[0,21],bi('Confidence weight / alpha 4','置信权重 / alpha 4'),[ORANGE,BLUE,TEAL]);n.update(low=r['confidence_example'][0],high=r['confidence_example'][1])
 elif topic=='content-based-recommendation':
  b['profile']=bars([bi('Science','科学'),bi('Music','音乐'),bi('Gardening','园艺'),bi('Long','长内容')],r['profile'][1:],[-1,1.5],bi('Fitted feature weight','拟合特征权重'),[TEAL,ORANGE,ORANGE,BLUE]);b['scores']=bars([bi('Item 4','物品4'),bi('Item 8','物品8'),bi('Item 5','物品5')],[r['scores'][4],r['scores'][8],r['scores'][5]],[-1.5,1],bi('Unbounded model score','无界模型分数'),[TEAL,TEAL,ORANGE]);n.update(intercept=r['profile'][0])
 else:
  b['rmse']=bars([bi('Linear','线性'),bi('FM','FM')],r['test_rmse'],[0,.8],bi('Synthetic held-out RMSE','合成留出RMSE'),[ORANGE,TEAL]);b['loss']=bars([bi('Initial','初始'),bi('1000 updates','1000次更新')],r['loss'],[0,5],bi('Regularized training loss','正则化训练损失'),[ORANGE,TEAL]);n.update(train=r['train_count'],test=r['test_count'])
 return audio.drawing.drawing.clean(d)
PANELS={
 'recommendation-systems':(('Candidates set the ceiling','候选决定上限'),('The ranker can only select items it receives.','排序器只能选收到的物品。'),[('candidate','Before ranking','排序之前'),('ranked','After ranking','排序之后')],[('past','Item 1: count by time 10','物品1：时刻10内次数'),('leaky','Item 1: includes future','物品1：混入未来次数')],('Authored labels and rules; no measured online gain.','标签与规则为教学设定；未测线上收益。')),
 'collaborative-filtering':(('Check the shared evidence','检查共同证据'),('Both neighbors share four raters with item 2.','两个邻居与物品2各有四位共同评分者。'),[('raw','Before shrinkage','收缩之前'),('shrunk','After shrinkage / beta 2','收缩之后 / beta 2')],[('prediction','Positive-neighbor prediction','正邻居预测'),('fallback','No-neighbor fallback','无邻居回退')],('Synthetic ratings; positive-neighbor variant.','合成评分；仅保留正邻居的变体。')),
 'matrix-factorization-recsys':(('Fit the observed cells','拟合已观察格子'),('164 training cells; 88 untouched held-out cells.','164个训练格子；88个未参与训练的留出格子。'),[('rmse','Same held-out cells','同一批留出格子'),('loss','Exact block updates','精确分块更新')],[('train','Training cells','训练格子数'),('test','Held-out cells','留出格子数')],('Rank-two synthetic truth; not a rating benchmark.','真值来自二维潜因子合成模型；不是评分基准。')),
 'implicit-feedback':(('Count is not preference','次数不是偏好标签'),('More positive events change the weight, not the binary target.','更多正事件改变权重，不改变二值目标。'),[('preference','Same positive target','相同的正目标'),('confidence','Different confidence','不同的置信权重')],[('low','1D solve / c = 2','一维求解 / c = 2'),('high','1D solve / c = 10','一维求解 / c = 10')],('1D numbers use fixed factors 1, 1 and ridge 1.','一维数值固定物品因子1、1，岭惩罚为1。')),
 'content-based-recommendation':(('The missing distinction','看不见的区别'),('Items 4 and 8 have identical attributes.','物品4与8的属性完全相同。'),[('profile','One fitted user profile','一个拟合用户画像'),('scores','Same features, same score','相同特征，相同分数')],[('intercept','Zero-feature score','零特征分数')],('Scores are not probabilities or causal explanations.','分数不是概率，贡献也不是因果解释。')),
 'factorization-machines':(('Learn the pair terms','学习成对交互'),('Three active fields: user, item and context.','三个活跃字段：用户、物品、情境。'),[('rmse','Linear versus interactions','线性与交互'),('loss','Batch gradient training','整批梯度训练')],[('train','Training rows','训练行数'),('test','Held-out rows','留出行数')],('FM-generated targets; favorable synthetic conditions.','目标由FM生成；这是有利的合成条件。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创推荐计算；非公共基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original synthetic recommendation computations; not public benchmarks.')
 c.para(intro[zh])
 for key,en,cn in panels:c.heading(en,cn);shared.draw_bars(c,key,d['bars'][key])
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
