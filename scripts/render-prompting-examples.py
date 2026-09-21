"""Compute013g prompting figures from the actual identical bilingual programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('in-context-learning','prompt-engineering','few-shot-prompting','structured-output')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013g/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original finite task inference, prompt-evaluation simulation, kernel classifier and bounded JSON validation; no language-model experiment.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='in-context-learning':
  rows=r['prefix_results'];b['support']=bars([bi('No examples','无示例'),bi('One pair','一对示例'),bi('Same pair twice','重复同一对'),bi('Two distinct inputs','两个不同输入')],[v['support'] for v in rows],[0,15],bi('Surviving affine hypotheses','存活仿射规则数'),[BLUE,ORANGE,ORANGE,TEAL])
  curve=r['ambiguity_curve'];p['variance']=plot([v['query'] for v in curve],[series('variance',[v['task_variance'] for v in curve],'Task variance','任务方差',BLUE)],[-2,2,0,8],bi('Query input / one observed pair','查询输入 / 只观察一对'),bi('Variance at five query points','五个查询点处的方差'))
  n.update(one_mean=rows[1]['mean'],identified_mean=rows[3]['mean'])
 elif topic=='prompt-engineering':
  rows=r['curves'];p['selection']=plot([v['candidates'] for v in rows],[series(k,[v[k] for v in rows],en,zh,c) for k,en,zh,c in [('exact_validation','Exact selected validation','精确入选验证分',BLUE),('simulated_validation','Simulated validation','模拟验证分',TEAL),('simulated_test','Untouched test','未参与筛选的测试',ORANGE)]],[1,64,0,1],bi('Number of candidate prompts','候选提示数量'),bi('Accuracy / authored independent model','准确率 / 原创独立模型'))
  q=r['metrics'];b['metrics']=bars([bi('Output coverage','输出覆盖率'),bi('Accuracy on valid','有效输出准确率'),bi('End-to-end accuracy','端到端准确率')],[q[k] for k in ['coverage','accuracy_on_valid','end_to_end_accuracy']],[0,1],bi('Four authored output records','四条原创输出记录'),[TEAL,BLUE,ORANGE])
  n.update(true_accuracy=r['all_candidates_true_accuracy'],repetitions=r['simulation_repeats'])
 elif topic=='few-shot-prompting':
  rows=sorted(r['order_results'],key=lambda x:x['gamma']);p['orders']=plot([v['gamma'] for v in rows],[series(k,[v[k] for v in rows],en,zh,c) for k,en,zh,c in [('raw_min','Worst raw order','最差原始顺序',ORANGE),('raw_mean','Mean raw order','原始顺序均值',BLUE),('ratio_min','Worst corrected order','最差修正顺序',TEAL)]],[.2,1,0,1],bi('Recency factor / gamma','近因因子 / gamma'),bi('Accuracy across all 24 orders','全部24顺序的准确率'))
  b['labels']=bars([bi('Balanced examples','平衡示例'),bi('Positive examples only','只有正类示例'),bi('All labels flipped','全部标签翻转')],[r['comparison'][k]['ratio'] for k in ['balanced','positive_only','flipped']],[0,1],bi('Ratio-corrected accuracy / gamma0.5','比值修正准确率 / gamma0.5'),[TEAL,BLUE,ORANGE]);n.update(orders=r['order_count'],lowest_corrected=rows[0]['ratio_min'])
 else:
  b['layers']=bars([bi('Ingestion profile','接入配置'),bi('Invoice schema','发票schema'),bi('Exact arithmetic','精确算术'),bi('Source evidence','来源证据')],[r['counts'][k] for k in ['parse','schema','arithmetic','evidence']],[0,14],bi('Surviving candidates / same 14 strings','剩余候选 / 同14条字符串'),[BLUE,BLUE,ORANGE,TEAL]);n.update(candidates=r['total_cases'],accepted=r['counts']['evidence'],retry_limit=r['retry_exhausted']['attempts'])
 return audio.drawing.drawing.clean(d)
PANELS={
'in-context-learning':(('Copies are not new clues','重复不等于新线索'),('A fixed family has 15 affine rules. Repeating 0 to 1 does not identify the slope.','固定候选含15条仿射规则；重复0到1不能确定斜率。'),[('bar','support','Which tasks remain?','还剩哪些任务？'),('plot','variance','Uncertainty moves with x','不确定性随查询改变')],[('one_mean','Mean at 2 / one pair','一对示例 / 在2处均值'),('identified_mean','Mean after 1 to 3','加入1到3后的均值')],('Five rules agree at zero but diverge elsewhere. This finite Bayesian estimator is not a Transformer.','五条规则在0处一致，在别处分歧；有限贝叶斯估计器不是Transformer。')),
'prompt-engineering':(('Selection can look like gain','筛选也能制造提升'),('Every synthetic candidate has true accuracy 0.5. Selection uses the same eight cases.','所有合成候选真实准确率都是0.5，选择时反复使用同八题。'),[('plot','selection','More candidates, higher peak','候选越多，峰值越高'),('bar','metrics','Keep the denominator','不要藏起分母')],[('true_accuracy','True candidate accuracy','候选真实准确率'),('repetitions','Synthetic searches per point','每点合成搜索次数')],('Validation rises while untouched tests stay near 0.5. No prompt was run through a language model.','验证分升高，独立测试仍在0.5附近；没有用语言模型实测提示。')),
'few-shot-prompting':(('Order changes the vote','换个顺序，结果变了'),('Four examples yield 24 orders. A fixed kernel classifier has an authored recency effect.','四示例共有24种顺序；固定核分类器加入了明确设定的近因效应。'),[('plot','orders','Enumerate every order','枚举每一种顺序'),('bar','labels','Labels still carry evidence','标签仍然提供证据')],[('orders','Distinct example orders','不同示例顺序'),('lowest_corrected','Worst corrected / gamma0.2','gamma0.2最差修正分')],('Correction can help without guaranteeing success. These curves are not measured language-model attention.','修正可能有帮助，但不是保证；曲线不是语言模型注意力实测。')),
'structured-output':(('JSON has several gates','JSON要过不止一道关'),('A wrong price can satisfy the schema and arithmetic while contradicting the source.','错误单价也能通过schema和算术，却与来源不符。'),[('bar','layers','Which records survive?','哪些记录通过？')],[('candidates','Authored candidate strings','原创候选字符串'),('accepted','Fully accepted records','全部检查通过的记录'),('retry_limit','Attempts before exhaustion','预算耗尽前尝试次数')],('Quantity 3.0 is integer-valued; true is not a number. This checks one bounded invoice contract, not every JSON Schema.','数量3.0是整数值，true不是数字；这里只检查有界发票合同，不是通用JSON Schema。'))}

def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的有限任务、提示与JSON验证计算；没有语言模型实验。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Finite task, prompting and JSON-validation computations from the article program; no language-model experiment.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  else:shared.draw_bars(c,key,d['bars'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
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
