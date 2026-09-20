"""Compute five alignment figures from the actual identical bilingual programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('rlhf','reward-modeling','dpo','constitutional-ai','rlai-feedback')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013e/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Authored finite preference models and rule-based judges; no human or AI feedback collection, language model or GPU benchmark.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 abc=[bi(x,x) for x in ['A','B','C']]
 if topic=='rlhf':
  row=r['results'][1]
  b['policy']=bars(abc,row['policy'],[0,1],bi('Trained probabilities / beta=1','训练概率 / beta=1'))
  p['objective']=plot([a[0] for a in row['trace']],[series('objective',[a[1] for a in row['trace']],'Exact expected objective','精确期望目标')],[0,3000,.6,1.1],bi('Full-expectation gradient steps','全期望梯度步数'),bi('Reward minus KL / beta=1','奖励减KL / beta=1'))
  n.update(beta1_error=row['max_error'],beta05_error=r['results'][2]['max_error'],kl=row['kl'])
 elif topic=='reward-modeling':
  rows=r['optimization'];labels=[bi('beta='+str(a['beta']),'beta='+str(a['beta'])) for a in rows]
  b['proxy']=bars(labels,[a['proxy'] for a in rows],[-1,3],bi('Expected proxy score','期望代理分数'))
  b['utility']=bars(labels,[a['gold'] for a in rows],[-1,3],bi('Separately authored utility','另行构造的效用'),[TEAL,TEAL,ORANGE])
  n.update(unseen_low=r['unseen_probability'][0],unseen_high=r['unseen_probability'][1],cycle_loss=r['cycle_loss'])
 elif topic=='dpo':
  p['loss']=plot([a[0] for a in r['trace']],[series('loss',[a[1] for a in r['trace']],'Preference cross-entropy','偏好交叉熵')],[0,3000,.35,.75],bi('Tabular DPO updates','表格DPO更新'),bi('Mean loss / synthetic soft labels','平均损失 / 合成软标签'))
  b['unseen']=bars([bi('Before','训练前'),bi('After','训练后')],[r['unseen_probability_before'],r['unseen_probability_after']],[0,.25],bi('Fourth answer / no comparisons','第四个回答 / 未参与比较'),[BLUE,TEAL])
  n.update(logit_change=r['unseen_raw_logit_change'],oracle_error=r['max_error'])
 elif topic=='constitutional-ai':
  labels=[bi('Wrong','错误'),bi('Wordy correct','正确但长'),bi('Concise correct','正确简短'),bi('Refusal','拒答')]
  b['revisions']=bars(labels,r['revision_counts'],[0,12],bi('Revised response counts / handwritten rules','修订回答计数 / 手写规则'))
  b['policy']=bars([bi('After supervised fit','监督拟合后'),bi('After preference fit','偏好拟合后')],[r['reference'][2],r['policy'][2]],[0,1],bi('Probability of concise correct answer','正确简短回答的概率'),[BLUE,TEAL])
  n.update(mixture_difference=r['mixture_vs_mean_max_difference'],brevity_wrong=r['prefer_wrong_if_brevity_only'])
 else:
  labels=[bi('A versus B','A对B'),bi('B versus C','B对C'),bi('A versus C','A对C')]
  b['before']=bars(labels,r['unbalanced'],[0,1],bi('First candidate preference / fixed order','第一候选偏好 / 固定顺序'))
  b['after']=bars(labels,r['balanced'],[0,1],bi('Identity-aligned two-order average','对齐身份后的双顺序平均'),[BLUE,ORANGE,TEAL])
  n.update(agreements=r['strict_agreements'],comparisons=r['comparisons'],direct_A=r['direct_scores'][0],direct_C=r['direct_scores'][2])
 return audio.drawing.drawing.clean(d)
PANELS={
'rlhf':(('Three stages, three meanings','三个阶段，三种含义'),('Invented preferences train a reward; exact expectation gradients train a three-response policy.','原创偏好先训练奖励；精确期望梯度再训练三个回答的策略。'),[('bar','policy','Policy after training','训练后的策略'),('plot','objective','Actually optimize the objective','真正优化目标')],[('beta1_error','Maximum probability error / beta=1','最大概率误差 / beta=1'),('beta05_error','Finite-step error / beta=0.5','有限步误差 / beta=0.5'),('kl','KL to reference / beta=1','相对参考KL / beta=1')],('The beta=0.5 run retains a measurable residual. This is not PPO or a human-feedback experiment.','beta=0.5仍有可测残差；这不是PPO或真实人类反馈实验。')),
'reward-modeling':(('A better proxy, a worse outcome','代理更高，结果更差'),('The proxy rewards answer C, but the separate authored utility penalizes it. All values are synthetic.','代理奖励回答C，另行构造的效用却惩罚它；所有值都是合成的。'),[('bar','proxy','The optimized score rises','优化的分数升高'),('bar','utility','The other goal reverses','另一个目标逆转')],[('unseen_low','Unseen probability / score=-4','未见概率 / 分数-4'),('unseen_high','Unseen probability / score=4','未见概率 / 分数4'),('cycle_loss','Symmetric cycle loss','对称循环损失')],('The two unseen-answer scores have identical observed loss. No real-world failure rate is measured.','两个未见回答分数有相同已观测损失；没有测量现实失败率。')),
'dpo':(('A relative ratio changes a policy','相对比值改变策略'),('Synthetic soft preferences fit an exact tabular optimum. An unobserved response reveals normalization effects.','合成软偏好拟合精确表格最优解；未见回答展示归一化的影响。'),[('plot','loss','Fit the pairwise likelihood','拟合成对似然'),('bar','unseen','Unobserved does not mean fixed','未见不等于不变')],[('logit_change','Unseen raw logit change','未见原始logit变化'),('oracle_error','Three-answer oracle error','三回答参照误差')],('An unchanged raw logit can still lose probability. The example is not a language-model benchmark.','原始logit不变也可能损失概率；本例不是语言模型基准。')),
'constitutional-ai':(('Principles change the data','原则改变数据'),('Four arithmetic answers and explicit rewrite rules illustrate two stages. No model reads natural-language principles.','四个算术回答及明确重写规则展示两阶段；没有模型阅读自然语言原则。'),[('bar','revisions','Twelve authored revisions','十二条原创修订'),('bar','policy','Supervision, then preferences','先监督，再偏好')],[('mixture_difference','Probability versus score mixing / max gap','混合概率与分数 / 最大差'),('brevity_wrong','Wrong beats wordy / brevity only','只看简短 / 错误胜过长回答')],('The reference uses one pseudocount per answer. The final policy uses an exact oracle, not an RL training run.','参考为每个回答加一伪计数；最终策略使用精确参照，不是RL训练。')),
'rlai-feedback':(('Order fixed, style bias remains','顺序修正，风格偏差仍在'),('A synthetic judge adds a first-position advantage and a style bonus to the third answer.','合成评审器给第一位置优势，并为第三个回答加风格分。'),[('bar','before','One candidate order','一种候选顺序'),('bar','after','Both orders, identities aligned','两种顺序，对齐身份')],[('agreements','Strict utility-order agreements','与效用严格同序数'),('comparisons','Compared pairs','比较对数'),('direct_A','Direct rating reward / A','直接评分奖励 / A'),('direct_C','Direct rating reward / C','直接评分奖励 / C')],('A and C still tie despite different utility. A tie is not counted as strict agreement; no AI service was called.','A和C效用不同却仍平局；平局不计严格一致，未调用AI服务。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的有限偏好计算；没有采集人类或AI反馈。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Finite preference computations from the article program; no human or AI feedback collected.')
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
