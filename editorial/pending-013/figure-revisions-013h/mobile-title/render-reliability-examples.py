"""Original reliability figures computed from identical bilingual manuscript programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('llm-hallucinations','llm-calibration','llm-distillation','model-merging','reasoning-evaluation','llm-limitations')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013h/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original finite reliability experiments; no language-model benchmark or model training reproduced.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='llm-hallucinations':
  b['claims']=bars([bi('Wrong date','错误日期'),bi('True city','真实城市'),bi('True founder','真实创办人'),bi('Wrong collection','错误藏品'),bi('True date','正确日期')],[v['inconsistency'] for v in r['claims']],[0,1],bi('Literal inconsistency / six samples','字面不一致 / 六个样本'),[ORANGE,TEAL,TEAL,ORANGE,TEAL]);n.update(precision=r['detection']['precision'],recall=r['detection']['recall'])
 elif topic=='llm-calibration':
  b['nll']=bars([bi('Test / raw','测试 / 原始'),bi('Test / scaled','测试 / 缩放'),bi('Shift / scaled','变化后 / 缩放')],[r['metrics']['test']['raw']['nll'],r['metrics']['test']['scaled']['nll'],r['metrics']['shift']['scaled']['nll']],[0,1],bi('NLL / nats per answer','NLL / 每答案nat'),[ORANGE,TEAL,BLUE]);n.update(temperature=r['temperature'],shift_ece=r['metrics']['shift']['scaled']['ece_l1'])
 elif topic=='llm-distillation':
  p['loss']=plot([v['theta'] for v in r['objective_curve']],[series(k,[v[k] for v in r['objective_curve']],en,zh,c) for k,en,zh,c in [('forward','Forward KL','正向KL',BLUE),('reverse','Reverse KL','反向KL',ORANGE)]],[-5,5,0,5],bi('Student logit / theta','学生logit / theta'),bi('Exact sequence KL / nats','精确序列KL / nat'));n.update(forward_mismatch=r['runs']['forward']['off_mode_mass'],reverse_mismatch=r['runs']['reverse_left']['off_mode_mass'])
 elif topic=='model-merging':
  p['outputs']=plot(r['x'],[series(k,r[k],en,zh,c) for k,en,zh,c in [('model_a','Original / aligned','原模型 / 对齐合并',TEAL),('naive_parameter_mean','Naive mean','直接平均',ORANGE)]],[-2,2,0,2],bi('Scalar input / x','标量输入 / x'),bi('Two-unit network output','双单元网络输出'));b['loss']=bars([bi('Uniform mean','均匀平均'),bi('TIES update','TIES更新')],[r['quadratic_losses']['uniform'],r['quadratic_losses']['ties']],[0,.3],bi('Authored quadratic loss','原创二次目标损失'),[TEAL,ORANGE]);n.update(naive_mse=r['naive_mse'])
 elif topic=='reasoning-evaluation':
  b['accuracy']=bars([bi('Grammar','语法程序'),bi('Memorized','记忆程序'),bi('Number sweeper','扫数程序')],[r['results'][k]['accuracy'] for k in ['grammar','memorized','sweeper']],[0,1],bi('Accuracy / twelve variants','准确率 / 十二变体'),[TEAL,ORANGE,BLUE]);b['robust']=bars([bi('Grammar','语法程序'),bi('Memorized','记忆程序'),bi('Number sweeper','扫数程序')],[r['results'][k]['all_variants_per_template'] for k in ['grammar','memorized','sweeper']],[0,1],bi('All variants correct / three templates','全部变体正确 / 三模板'),[TEAL,ORANGE,BLUE]);n.update(templates=3)
 else:
  b['information']=bars([bi('Observe a','观察a'),bi('Observe a,c','观察a,c'),bi('Observe a,b','观察a,b')],[r['bounds'][k]['accuracy_bound'] for k in ['observe_a','add_irrelevant_c','add_relevant_b']],[0,1],bi('Best accuracy / uniform eight worlds','最优准确率 / 均匀八世界'),[ORANGE,BLUE,TEAL]);b['shift']=bars([bi('Training prior','训练先验'),bi('Balanced b','b均衡'),bi('Reversed b','b反转')],[r['distribution_shift'][k] for k in ['training','shifted','reversed']],[0,1],bi('Fixed rule accuracy / predict a','固定规则准确率 / 预测a'),[TEAL,BLUE,ORANGE]);n.update(worlds=8)
 return audio.drawing.drawing.clean(d)
PANELS={
'llm-hallucinations':(('Agreement can share an error','一致也能共同犯错'),('The fictional document and all six samples repeat the wrong date.','虚构文档与六个样本都重复错误日期。'),[('bar','claims','Which claims get flagged?','哪些断言会被标记？')],[('precision','Precision / threshold 0.5','精确率 / 阈值0.5'),('recall','Recall / threshold 0.5','召回率 / 阈值0.5')],('Missing mentions raise this simple score. It measures literal agreement, not truth.','未提及会抬高这一简化分数；它衡量字面一致性，不是真值。')),
'llm-calibration':(('Confidence on another scale','换一把置信度刻度'),('Fit on a separate authored split; keep the answer ranking fixed.','在单独的原创数据划分上拟合，答案排序保持不变。'),[('bar','nll','Test and shifted populations','测试与变化后的人群')],[('temperature','Fitted temperature','拟合温度'),('shift_ece','Shift / five-bin L1 ECE','变化后 / 五箱L1 ECE')],('Calibration can improve probabilities without improving which answers rank first.','校准能改善概率，却未必改变哪些答案排在前面。')),
'llm-distillation':(('Two modes, limited capacity','两个模式，受限容量'),('An independent two-token student cannot copy the first token.','独立双token学生无法根据第一个token做复制。'),[('plot','loss','Direction changes the objective','方向改变目标')],[('forward_mismatch','Mismatch mass / forward fit','不匹配概率 / 正向拟合'),('reverse_mismatch','Mismatch mass / reverse fit','不匹配概率 / 反向拟合')],('Reverse KL can favor one mode and lose the other. No large model is trained here.','反向KL可能保住一个模式、丢失另一个；这里没有训练大模型。')),
'model-merging':(('Align before averaging','平均之前先对齐'),('Two identical functions use permuted hidden units.','两个相同函数使用了置换后的隐藏单元。'),[('plot','outputs','Same function, different coordinates','同一函数，不同坐标'),('bar','loss','A separate quadratic task','另一项二次任务')],[('naive_mse','Naive merge MSE / nine inputs','直接合并MSE / 九输入')],('Parameter means differ from output ensembles. TIES does not optimize every objective.','参数均值不同于输出集成；TIES不会优化每一种目标。')),
'reasoning-evaluation':(('Same score, different errors','同分，不同错误'),('Three original arithmetic templates have four variants each.','三个原创算术模板，各有四种变体。'),[('bar','accuracy','A total hides the cause','总分藏起原因'),('bar','robust','Require every variant to pass','要求每个变体都通过')],[('templates','Source templates','来源模板数')],('Memorization fails new quantities; the sweeper fails irrelevant labels. These are rule programs.','记忆程序错在新数量，扫数程序错在无关标签；它们都是规则程序。')),
'llm-limitations':(('The missing bit still matters','缺失的比特仍然关键'),('The answer is a XOR b. Independent c supplies no missing evidence.','答案是a XOR b；独立的c不补充所缺证据。'),[('bar','information','Which information helps?','哪些信息有帮助？'),('bar','shift','A rule under changing priors','先验改变后的规则')],[('worlds','Enumerated worlds','枚举世界数')],('This is a finite information bound, not a measured accuracy ceiling for LLMs.','这是有限信息上限，不是实测LLM准确率上限。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创有限可靠性计算；不是语言模型性能实验。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original finite reliability calculations from the article program; not language-model performance experiments.')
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
