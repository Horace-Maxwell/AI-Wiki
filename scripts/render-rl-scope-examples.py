"""Original temporal abstraction, constraints and evaluation figures from actual MDX and bound full-seed runs."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
s=importlib.util.spec_from_file_location('rl_scope_base',R/'scripts/render-knowledge-graph-examples.py');base=importlib.util.module_from_spec(s);s.loader.exec_module(base)
audio,bi=base.audio,base.bi
TOPICS=('hierarchical-rl','safe-rl','rl-evaluation')
def grid(values,rows,columns,domain):return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError(topic)
 paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015i/{topic}/{l}.mdx') for l in ('en','zh')]
 codes=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths];assert len(codes[0])==1 and codes[0]==codes[1]
 program=codes[0][0]+'\n';m=types.ModuleType(topic);exec(compile(program,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015i-drafts.json').read_text());inputs=[P/f'program-templates-015i/{topic}.py',P/'manuscripts-015i-review/all-seeds.json']
 for p in inputs:assert hashlib.sha256(p.read_bytes()).hexdigest()==checkpoint['files'][str(p.relative_to(R))]
 assert program==inputs[0].read_text();all_runs=json.loads(inputs[1].read_text());rows=all_runs[topic]
 d=dict(programSHA256=hashlib.sha256(program.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),result=dict(runs=rows),numbers={},bars={},plots={},grids={},scope='Original finite option/CMDP calculations and synthetic benchmark data. Actual MDX all-setting results reused, not a fresh run, learned Option-Critic, CPO or real RL benchmark.')
 g,n=d['grids'],d['numbers']
 r=next(x for x in rows if x['seed']==0 and (topic!='hierarchical-rl' or x['samples_per_option_start']==32))
 if topic=='hierarchical-rl':
  labels=[('Primitive','原始'),('Segments','分段'),('Detour','绕路')];names=['primitive','segments','restricted']
  g['value']=grid([[r['exact'][name]['value']] for name in names],labels,[('True value','真实价值')],[0,.5])
  g['time']=grid([[r['exact'][name]['expected_steps'],r['exact'][name]['expected_decisions']] for name in names],labels,[('Steps','环境步'),('Decisions','决策')],[0,16])
  g['predictions']=grid([[next(x for x in rows if x['seed']==i and x['samples_per_option_start']==budget)['learned']['predicted'] for budget in (8,32,128)] for i in range(8)],[(str(i),str(i)) for i in range(8)],[('N=8','N=8'),('N=32','N=32'),('N=128','N=128')],[.35,.5])
  n.update(real_steps=r['real_steps'],option_runs=r['option_runs'],duration=r['segment_duration'],expected_discount=r['segment_discount'],mean_duration_discount=r['discount_at_mean_duration'])
 elif topic=='safe-rl':
  n.update(budget=r['budget'],optimal_reward=r['optimal']['reward'],incident=r['optimal_incident_probability'],queries=r['generative_queries'],violating_iterates=r['dual']['violating_iterates'])
  g['evaluation']=grid([[x['evaluation'][k] for k in ('reward','cost','violation')] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('Reward','奖励'),('Cost','成本'),('Excess','违约量')],[0,5])
  g['dual']=grid([[x[k] for k in ('reward','cost')] for x in [r['optimal'],r['dual']['average'],r['dual']['last']]],[('Opt mix','最优混合'),('200 avg','200平均'),('Last','末轮')],[('Reward','奖励'),('Cost','成本')],[0,6])
 else:
  g['metrics']=grid([[r['metrics'][name][k] for k in ('mean','iqm','median_task_means','gap')] for name in ('A','B')],[('A','A'),('B','B')],[('Mean','均值'),('IQM','IQM'),('Median','中位'),('Gap','缺口')],[0,1.6])
  g['profiles']=grid([[r['profiles'][name][i] for name in ('A','B')] for i in range(5)],[(str(x),str(x)) for x in r['thresholds']],[('A','A'),('B','B')],[0,1])
  g['intervals']=grid([[x['iqm_difference']]+x['intervals']['iqm_difference'] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('A-B IQM','A-B IQM'),('Low','下界'),('High','上界')],[-.1,.45])
  g['units']=grid([r['intervals'][k] for k in ('a_mean','naive_a_mean')],[('Training','训练单元'),('Episodes','误用回合')],[('Low','下界'),('High','上界')],[.9,1.05])
  n.update(training_runs=r['training_runs_per_task'],episodes=r['episodes_per_run'],bootstrap=r['bootstrap_repetitions'])
 return audio.drawing.drawing.clean(d)
def render(topic,d,zh,mobile):
 titles={'hierarchical-rl':('Skills keep the clock','技能也需要时钟'),'safe-rl':('The budget is an expectation','预算约束的是期望'),'rl-evaluation':('Which conclusion survives?','哪一种结论站得住？')}
 en,cn=titles[topic];c=audio.AudioFigure(360 if mobile else 640,cn if zh else en,zh);t=c.choose
 desc=t('Original computed duration, expected-cost and statistical-unit comparisons.','原创持续时间、期望成本和统计单元计算对照。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def matrix(k):base.matrix(c,k,d['grids'][k])
 def num(k,en,cn):c.number(d,k,en,cn)
 if topic=='hierarchical-rl':
  c.para(t('One call to a poor skill can take longer. Exact corridor models.','差技能即使只调用一次，也会走更久；走廊精确模型。'));matrix('value');matrix('time')
  c.heading('Predictions / all 24 settings','预测 / 全部24设置');c.para(t('N trajectories per initiation pair. Every selected policy has true value .411013.','N为每启动点轨迹数；选定策略的真实价值均约.411013。'));matrix('predictions')
  num('real_steps','Real steps / seed 0 / N=32','真实步 / 种子0 / N=32');num('option_runs','Option executions / same run','同次技能执行数');num('duration','Mean duration / reach midpoint','到中点平均时长');num('expected_discount','Expected gamma to duration','实际折扣的期望');num('mean_duration_discount','Gamma to mean duration','按平均时长算折扣')
 elif topic=='safe-rl':
  num('budget','Expected cost budget','期望成本预算');num('optimal_reward','Exact feasible optimum / reward','精确可行最优奖励');num('incident','Its incident probability','该最优策略事件概率')
  c.heading('Empirical fit, true evaluation','经验拟合，真实评价');c.para(t('All eight seeds. Five empirical solutions violate the true expected-cost budget.','全部八种子；五个经验解实际平均成本超标。'));matrix('evaluation')
  c.heading('Finite dual updates still violate','有限对偶更新仍会超标');matrix('dual');num('violating_iterates','Violating iterates / 200','200轮中违约轮数');num('queries','Generative queries / seed','每种子生成式查询')
  c.para(t('Expected feasibility is not an incident-free trajectory guarantee.','平均可行不等于每条轨迹无事件。'))
 else:
  c.para(t('Synthetic data only. Seed 0; median is the median of task means.','仅合成数据；种子0，中位指任务均值的中位数。'));matrix('metrics')
  c.heading('Fraction above threshold','超过阈值的比例');matrix('profiles')
  c.heading('IQM difference / all seeds','IQM差 / 全部种子');c.para(t('Nominal 95% percentile intervals; small samples are not coverage guarantees.','标称95%百分位区间，小样本覆盖没有保证。'));matrix('intervals')
  c.heading('Same mean, wrong units','同样均值，错误单元');c.para(t('Seed 0 A mean: treating episodes as independent training outcomes narrows the interval.','种子0的A均值：误把回合当独立训练结果，区间变窄。'));matrix('units')
  num('training_runs','Independent training outcomes / task','每任务独立训练结果');num('episodes','Evaluation episodes / outcome','每结果评价回合');num('bootstrap','Bootstrap replications','重采样次数')
 c.para(t('Cells show three significant digits. Original teaching calculations.','表格保留三位有效数字；原创教学计算。'))
 return c.finish()

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--production',action='store_true');args=ap.parse_args();out={}
 for t in TOPICS:
  d=compute(t,args.production);folder=R/f'public/examples/generative/{t}';out[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2)+'\n'
  for l in ('en','zh'):
   for mobile in (False,True):out[folder/(l+('-mobile' if mobile else '')+'.svg')]=render(t,d,l=='zh',mobile)
 for p,text in out.items():
  if p.exists() and p.read_text()!=text:raise ValueError('Preserve original asset: '+str(p))
 for p,text in out.items():
  p.parent.mkdir(parents=True,exist_ok=True)
  if not p.exists():
   with p.open('x') as f:f.write(text)
 print('Three groups,twelveSVGs; existing assets preserved.')
if __name__=='__main__':main()
