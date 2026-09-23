"""Compute five original advanced-recommendation figures from paired article programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('advanced_recs_drawing_base',R/'scripts/render-vector-index-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,bars=base.bi,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('two-tower-models','sequential-recommendation','ranking-objectives','cold-start','recommendation-diversity')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014d/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(json.dumps(m.demo(),allow_nan=False)),numbers={},plots={},bars={},grids={},scope='Original synthetic recommendation teaching computations; not public benchmarks or measured user benefit.')
 r,n,b=d['result'],d['numbers'],d['bars']
 if topic=='two-tower-models':
  b['training']=bars([bi('Initial','初始'),bi('600 updates','600次更新')],r['loss'],[0,2],bi('Regularized full-catalog loss','正则化全目录损失'),[ORANGE,TEAL])
  s=r['sampling_example'];b['sampling']=bars([bi('Naive expectation','朴素期望'),bi('Weighted expectation','加权期望'),bi('Exact sum','精确总和')],[s['naive_expectation'],s['importance_expectation'],s['full_sum']],[0,7],bi('Separate three-weight example','独立的三权重例子'),[ORANGE,TEAL,BLUE]);n.update(stale_id=r['stale_first'][0],fresh_id=r['fresh_first'][0])
 elif topic=='sequential-recommendation':
  labels=[bi('Order '+str(i),str(i)+'阶') for i in range(3)]
  b['hit']=bars(labels,[x['hit_at_1'] for x in r['rows']],[0,1],bi('Hit at 1 / eight cases','八例的首项命中率'),[ORANGE,BLUE,TEAL]);b['nll']=bars(labels,[x['nll'] for x in r['rows']],[0,1.6],bi('Mean negative log probability','平均负对数概率'),[ORANGE,BLUE,TEAL]);n.update(transitions=r['training_transitions'],sessions=r['training_sessions'])
 elif topic=='ranking-objectives':
  labels=[bi('Pointwise','点式'),bi('Pairwise','成对'),bi('Listwise','列表')]
  b['ndcg']=bars(labels,[sum(x['ndcg'])/len(x['ndcg']) for x in r['rows']],[0,1],bi('Mean training NDCG at 3','训练NDCG@3均值'),[ORANGE,BLUE,TEAL]);b['shift']=bars([bi('Original scores','原分数'),bi('All scores +10','全部加10')],r['offset_example']['pointwise'],[0,45],bi('Pointwise data loss','点式数据损失'),[BLUE,ORANGE]);n.update(pair_before=r['offset_example']['pairwise'][0],pair_after=r['offset_example']['pairwise'][1])
 elif topic=='cold-start':
  labels=[bi('Warm / warm','暖 / 暖'),bi('New user / warm','新用户 / 暖'),bi('Warm / new item','暖 / 新物品'),bi('Both new','双新')]
  for key,model,unit,color in [('identity','id-only',bi('Identity-bias RMSE','身份偏置RMSE'),ORANGE),('metadata','hybrid',bi('Attribute-cross RMSE','属性交叉RMSE'),TEAL)]:b[key]=bars(labels,[x['rmse'] for x in r['metrics'][model].values()],[0,.5],unit,[color]*4)
  n.update(training=r['training_pairs'],testing=r['test_pairs'],missing=r['missing_user_metadata']['new-user/warm']['rmse'])
 else:
  labels=[bi('Lambda 1','lambda 1'),bi('Lambda 0.7','lambda 0.7'),bi('Lambda 0.2','lambda 0.2')]
  b['relevance']=bars(labels,[x['mean_relevance'] for x in r['rows']],[0,1],bi('Mean supplied relevance','给定相关性均值'),[BLUE,TEAL,ORANGE]);b['diversity']=bars(labels,[x['mean_dissimilarity'] for x in r['rows']],[0,1],bi('Mean pair dissimilarity','配对不相似度均值'),[BLUE,TEAL,ORANGE]);n.update(coverage_middle=r['rows'][1]['category_coverage'],coverage_low=r['rows'][2]['category_coverage'])
 return audio.drawing.drawing.clean(d)
PANELS={
 'two-tower-models':(('Two towers, one loss','两座塔，一个损失'),('Both nonlinear encoders are updated by the same training loss.','同一训练损失更新两个非线性编码器。'),[('training','Joint learning','联合学习'),('sampling','Weighting is a separate test','权重是另一个检验')],[('stale_id','Changed item: stale top ID','修改物品后：旧缓存首项ID'),('fresh_id','Changed item: fresh top ID','修改物品后：新缓存首项ID')],('An unbiased sum estimate does not imply an unbiased log loss.','和估计无偏，不代表对数损失无偏。')),
 'sequential-recommendation':(('The suffix changes next','后缀改变下一项'),('Same last item; a second previous item distinguishes the cases.','最后一项相同，再看前一项就能区分情境。'),[('hit','Top-choice decisions','首选决定'),('nll','Probability of the target','目标的概率')],[('transitions','Training transitions','训练转移数'),('sessions','Training sessions','训练会话数')],('Synthetic repeated patterns; count model, not SASRec training.','重复的合成模式；计数模型，非SASRec训练。')),
 'ranking-objectives':(('The loss sets the task','损失定义任务'),('One linear scorer; three objectives on three authored lists.','同一线性评分器，三种目标、三份设定列表。'),[('ndcg','Fit these training lists','拟合这些训练列表'),('shift','Same order, another scale','同一顺序，不同尺度')],[('pair_before','Pair loss before score shift','平移前成对损失'),('pair_after','Pair loss after score shift','平移后成对损失')],('Data losses only in the shift test; no held-out quality claim.','平移检验只看数据损失；不声称留出质量。')),
 'cold-start':(('Four different test groups','四个不同测试组'),('Group counts: 9, 12, 12, 4; metadata exists before interaction.','各组9、12、12、4例；元数据先于交互存在。'),[('identity','Without attribute crosses','没有属性交叉'),('metadata','With attribute crosses','加入属性交叉')],[('training','Training pairs','训练配对数'),('testing','Held-out pairs','留出配对数'),('missing','New-user/warm: attributes lost','新用户/暖：属性缺失RMSE')],('Truth is generated from crosses; not a LightFM reproduction.','真值由属性交叉生成；不是LightFM复现。')),
 'recommendation-diversity':(('Different can be irrelevant','不同也可能不相关'),('Three selected items; lower lambda gives redundancy more weight.','选三项；lambda越小，冗余权重越高。'),[('relevance','What relevance is retained?','保留了多少相关性？'),('diversity','How different are the items?','物品相差多大？')],[('coverage_middle','Category coverage / lambda 0.7','类别覆盖 / lambda 0.7'),('coverage_low','Category coverage / lambda 0.2','类别覆盖 / lambda 0.2')],('Both cover 3 of 4 categories; one admits relevance 0.35.','都覆盖四类中的三类，一组却选入相关性0.35。'))}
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
