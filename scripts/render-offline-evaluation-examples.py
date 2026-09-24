"""Original offline learning/OPE figures from actual MDX and bound full-seed runs."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
s=importlib.util.spec_from_file_location('offline_base',R/'scripts/render-knowledge-graph-examples.py');base=importlib.util.module_from_spec(s);s.loader.exec_module(base)
audio,bi=base.audio,base.bi
TOPICS=('offline-rl','off-policy-evaluation')
def grid(values,rows,columns,domain):return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError(topic)
 paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015g/{topic}/{l}.mdx') for l in ('en','zh')]
 codes=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths];assert len(codes[0])==1 and codes[0]==codes[1]
 program=codes[0][0]+'\n';m=types.ModuleType(topic);exec(compile(program,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015g-drafts.json').read_text());inputs=[P/f'program-templates-015g/{topic}.py',P/'manuscripts-015g-initial/all-seeds.json']
 for p in inputs:assert hashlib.sha256(p.read_bytes()).hexdigest()==checkpoint['files'][str(p.relative_to(R))]
 assert program==inputs[0].read_text();all_runs=json.loads(inputs[1].read_text());rows=all_runs[topic]
 d=dict(programSHA256=hashlib.sha256(program.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),result=dict(runs=rows),numbers={},bars={},plots={},grids={},scope='Original two-stage fixed-data tasks. Actual MDX full-seed results reused, not paper benchmarks or a new training run. The two tasks intentionally differ in continue cost and reward noise.')
 g,n=d['grids'],d['numbers']
 if topic=='offline-rl':
  r=next(x for x in rows if x['seed']==0 and x['rare_probability']==.05)
  g['counts']=grid(r['counts'],[('Entry','入口'),('Next','下一处')],[('Action0','动作0'),('Action1','动作1')],[0,64])
  g['fqi']=grid([[next(x for x in rows if x['seed']==seed and x['rare_probability']==rare)['methods'][0]['real_return'] for rare in (0,.05,.5)] for seed in range(8)],[(str(i),str(i)) for i in range(8)],[('p=0','p=0'),('p=.05','p=.05'),('p=.5','p=.5')],[-2,1])
  g['methods']=grid([[sum(x['methods'][i]['real_return'] for x in rows if x['rare_probability']==rare)/8 for i in range(5)] for rare in (0,.05,.5)],[('p=0','p=0'),('p=.05','p=.05'),('p=.5','p=.5')],[('Q','Q'),('C.1','C.1'),('C1','C1'),('Sup','支持'),('BC','克隆')],[-2,1])
  g['values']=grid([[v['predicted_start'],v['real_return']] for v in r['methods'][:3]],[('alpha0','alpha0'),('alpha.1','alpha.1'),('alpha1','alpha1')],[('Q max','Q最大'),('Real','真实')],[0,1])
  n.update(real_transitions=r['real_transitions'],gradient_steps=r['methods'][0]['gradient_steps'],target_entries=r['methods'][0]['transition_targets'])
 else:
  r=rows[0];mu,pi=r['behavior'],r['target']
  g['probabilities']=grid([[mu[s][0],pi[s][0],mu[s][1],pi[s][1]] for s in (0,1)],[('Entry','入口'),('Next','下一处')],[('M0','M0'),('P0','P0'),('M1','M1'),('P1','P1')],[0,1])
  g['estimates']=grid([[x['estimates'][key] for key in ('is_value','pdis','dr')] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('IS','IS'),('PDIS','PDIS'),('DR','DR')],[-3.5,.75])
  g['coverage']=grid([[x['evaluation_counts'][1][1],x['estimates']['effective_sample_size']] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('Rare n','罕见计数'),('ESS','ESS')],[0,64])
  n.update(true_value=r['true_target_value'],max_weight=r['estimates']['max_weight'],clipped_is=r['estimates']['clipped_is'],fitting_trajectories=r['fitting_trajectories'],evaluation_trajectories=r['estimates']['trajectories'])
 return audio.drawing.drawing.clean(d)
def render(topic,d,zh,mobile):
 title=('缺少的动作' if zh else 'The missing action') if topic=='offline-rl' else ('权重告诉了你什么？' if zh else 'What do weights tell us?')
 c=audio.AudioFigure(360 if mobile else 640,title,zh);t=c.choose
 desc=t('Original computed comparison of coverage, conservative policy fitting and logged-policy evaluation.','原创数据覆盖、保守策略拟合与日志策略评价计算对照。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def matrix(k):base.matrix(c,k,d['grids'][k])
 def num(k,en,cn):c.number(d,k,en,cn)
 if topic=='offline-rl':
  c.para(t('Seed 0; rare-action probability .05; recorded counts.','种子0；罕见动作概率.05；记录计数。'));matrix('counts')
  c.heading('Ordinary fit / all seeds','普通拟合 / 全部种子');c.para(t('Exact real policy returns. p is the rare-action probability.','策略精确真实回报；p为罕见动作概率。'));matrix('fqi')
  c.heading('Five methods / mean returns','五种方法 / 平均回报');c.para(t('Means over all eight seeds. Q: ordinary; C: CQL alpha; Sup: support; BC: cloning.','全部八种子均值。Q普通拟合；C为CQL系数；支持为支持集法。'));matrix('methods')
  c.heading('Prediction is not a certificate','预测值不是证书');c.para(t('Seed 0, p=.05. A stronger penalty selects the .4 exit.','种子0，p=.05；更强惩罚选了.4的退出。'));matrix('values')
  num('real_transitions','Shared real transitions','共用真实转移');num('gradient_steps','Full-batch updates / alpha','每alpha全批更新');num('target_entries','Target entries / alpha','每alpha目标条目')
  c.para(t('Each update reads the full log. No new interaction in fitting.','每次更新读取全日志，拟合不新增交互。'))
 else:
  c.para(t('M: behavior; P: target. Suffix 0/1 is the action.','M为行为、P为目标；后缀0/1为动作。'));matrix('probabilities')
  num('true_value','True target return / teaching oracle','教学真值 / 目标回报');num('max_weight','Largest observed weight / seed 0','种子0观察到的最大权重')
  c.heading('Estimates / all seeds','估计结果 / 全部种子');matrix('estimates')
  c.heading('ESS can miss missing actions','ESS也会漏看缺失动作');c.para(t('Same 64 evaluation episodes. Some runs have zero rare actions and ESS near 48.','同64个评价回合；有些运行罕见动作0次，ESS仍近48。'));matrix('coverage')
  num('clipped_is','Capped IS / seed 0 / cap 5','种子0截断IS / 上限5')
  num('fitting_trajectories','Separate fitting trajectories','另行拟合轨迹');num('evaluation_trajectories','Evaluation trajectories','评价轨迹')
  c.para(t('Weight diagnostics are not accuracy or deployment guarantees.','权重诊断不保证准确或可安全部署。'))
 c.para(t('Tables show three significant digits. Original finite teaching tasks.','表格保留三位有效数字；原创有限教学任务。'))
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
 print('Two groups,eightSVGs; existing assets preserved.')
if __name__=='__main__':main()
