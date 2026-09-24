"""Original 015c figures from actual bilingual programs and input-bound run evidence."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,math,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
spec=importlib.util.spec_from_file_location('control_drawing_base',R/'scripts/render-knowledge-graph-examples.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('ddpg','td3','maximum-entropy-rl','sac')
TITLES=[('A value is not a derivative','值接近，不等于导数接近'),('Three separate changes','三个改动分别看'),('Value includes entropy','软价值包含熵'),('A transformed density','压缩动作后的密度')]


def grid(values,rows,columns,domain):
 return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)


def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015c/{topic}/{l}.mdx') for l in ('en','zh')]
 blocks=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Identical bilingual programs required')
 code=blocks[0][0]+'\n';m=types.ModuleType('fig_'+topic.replace('-','_'));exec(compile(code,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015c-drafts.json').read_text())
 inputs=[P/'program-templates-015c'/f'{topic}.py',P/'manuscripts-015c-initial/all-seeds.json']
 for f in inputs:
  assert hashlib.sha256(f.read_bytes()).hexdigest()==checkpoint['files'][str(f.relative_to(R))],('Stale input',f)
 assert code==inputs[0].read_text(),'Recorded runs must use this exact program'
 runs=json.loads(inputs[1].read_text())
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),
        numbers={},bars={},plots={},grids={},scope='Original low-dimensional two-step control and finite soft Bellman examples; cached actual-MDX training is SHA-bound, not benchmark reproduction.')
 n,b,p,g=d['numbers'],d['bars'],d['plots'],d['grids']
 if topic=='ddpg':
  r=runs[0]['ddpg'];d['result']=r;actions=[-1+i/50 for i in range(101)]
  p['critic']=plot(actions,[series('learned',[m.value(r['critic'][0],0.8,a) for a in actions],'Learned Q','学习Q',BLUE),series('optimal',[1.9-(a-0.4)**2 for a in actions],'Optimal Q','最优Q',TEAL)],[-1,1,-0.2,2],bi('Action / phase 0, x = 0.8','动作 / 阶段0，x=0.8'),bi('Value / seed 0','价值 / 种子0'))
  xs=[-0.003+i*0.00005 for i in range(121)]
  p['ripple']=plot(xs,[series('approx',[0.01*math.sin(1000*a) for a in xs],'Approximate Q','近似Q',ORANGE),series('true',[0]*len(xs),'True Q = 0','真Q = 0',TEAL)],[-0.003,0.003,-0.011,0.011],bi('Action / separate counterexample','动作 / 另一个反例'),bi('Value error','价值误差'))
  n.update(learned_action=m.policy(r['actor'][0],0.8),optimal_action=0.4,value_error_bound=0.01,derivative_at_zero=10.0,mean_return=sum(v['ddpg']['final'] for v in runs)/8)
 elif topic=='td3':
  d['result']={'runs':[{k:r[k] for k in ('seed','ddpg','td3')} for r in runs]}
  labels=[bi('Raw noise','原始噪声'),bi('Clipped noise','裁剪噪声'),bi('Action + noise','动作加噪声'),bi('Bounded action','有界动作')]
  b['clips']=bars(labels,[0.8,m.clip(0.8,-0.2,0.2),0.95+m.clip(0.8,-0.2,0.2),m.smooth_action(0.95,0.8)],[0,1.2],bi('Target action = 0.95; noise cap = 0.2','目标动作0.95；噪声上限0.2'),[ORANGE,TEAL,ORANGE,BLUE])
  g['clock']=grid([[1,int(m.actor_due(k,2)),int(m.actor_due(k,2))] for k in range(1,7)],[(str(k),str(k)) for k in range(1,7)],[('Critics','评论家'),('Actor','演员'),('Targets','目标')],[0,1])
  b['counts']=bars([bi('DDPG actor','DDPG演员'),bi('TD3 actor','TD3演员')],[runs[0]['ddpg']['actor_updates'],runs[0]['td3']['actor_updates']],[0,6000],bi('Same 5800 critic minibatch updates','同为5800次评论家批更新'),[BLUE,TEAL])
  n.update(ddpg_return=sum(v['ddpg']['final'] for v in runs)/8,td3_return=sum(v['td3']['final'] for v in runs)/8,biased_minimum=min(1.1,1.2),true_value=1.0)
 elif topic=='maximum-entropy-rl':
  temperatures=[0.01+i*0.0495 for i in range(21)];results=[m.solve(a) for a in temperatures]
  p['policy']=plot(temperatures,[series('stay',[r['policy'][0][0] for r in results],'Stay','留下',BLUE),series('go',[r['policy'][0][1] for r in results],'Enter state 1','进入状态1',TEAL)],[0,1,0,1],bi('Temperature alpha','温度alpha'),bi('State 0 action probability','状态0动作概率'))
  four=[m.solve(a) for a in (0.01,0.1,0.5,1)];d['result']=four
  b['values']=bars([bi('alpha = '+str(r['alpha']),'alpha = '+str(r['alpha'])) for r in four],[r['value'][0] for r in four],[0,9],bi('Soft value at state 0 / includes entropy','状态0软价值 / 包含熵'),[BLUE,TEAL,ORANGE,BLUE])
  n.update(hard_value=2.0,max_residual=max(r['residual'] for r in four),zero_scores_value=m.soft_value([0,0],0.5))
 else:
  d['result']={'runs':[r['sac'] for r in runs]};actor=[0,0.6,0,-0.5]
  us=[-3+i/20 for i in range(121)];triples=[m.sample(actor,0,(u-0.6)/math.exp(-0.5)) for u in us]
  normal=[math.exp(-0.5*((u-0.6)/math.exp(-0.5))**2+0.5)/math.sqrt(2*math.pi) for u in us]
  p['density']=plot([r[0] for r in triples],[series('correct',[math.exp(r[1]) for r in triples],'Action density','动作密度',BLUE),series('uncorrected',normal,'Latent density only','未修正潜变量密度',ORANGE)],[-1,1,0,2.5],bi('Action a = tanh(u)','动作a = tanh(u)'),bi('Density / mu=0.6, log std=-0.5','密度 / mu=0.6，log std=-0.5'))
  b['temperature']=bars([bi('H = -0.5','H = -0.5'),bi('H = -0.2','H = -0.2'),bi('H = 0.1','H = 0.1')],[0.2*(h+0.2) for h in (-0.5,-0.2,0.1)],[-0.07,0.07],bi('Log-temperature gradient / target H=-0.2','对数温度梯度 / 目标熵-0.2'),[ORANGE,BLUE,TEAL])
  g['seeds']=grid([[r['sac'][k] for k in ('deterministic_final','stochastic_reward','stochastic_soft_return')] for r in runs],[(str(k),str(k)) for k in range(8)],[('Det.','确定性'),('Reward','奖励'),('Soft','软回报')],[0,1.9])
  n.update(seed_zero_entropy=runs[0]['sac']['mean_entropy'],fixed_alpha=0.1)
 return audio.drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
 c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
 desc=t('Calculated control gradients, target clipping, soft values and action densities; original teaching examples.','计算控制梯度、目标裁剪、软价值和动作密度；原创教学例。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def num(k,en,cn):c.number(d,k,en,cn)
 def bar(k):shared.draw_bars(c,k,d['bars'][k])
 def matrix(k):base.matrix(c,k,d['grids'][k])
 if topic=='ddpg':
  c.para(t('Two-step control; seed 0 after actual training.','两步控制；种子0真实训练后。'));c.chart('critic',d['plots']['critic'])
  num('learned_action','Learned action at x=0.8','x=0.8的学习动作');num('optimal_action','Optimal action','最优动作');num('mean_return','Mean return / all eight seeds','全部八种子的平均回报')
  c.heading('Separate value-error counterexample','另一个价值误差反例');c.chart('ripple',d['plots']['ripple'])
  num('value_error_bound','Absolute value-error bound','价值绝对误差上界');num('derivative_at_zero','Wrong action derivative at zero','零点处的错误动作导数')
  c.para(t('A small value error does not certify its derivative.','价值误差小，不保证动作导数正确。'))
 elif topic=='td3':
  c.para(t('Clip noise first, then enforce action bounds.','先裁噪声，再限制动作范围。'));bar('clips')
  c.heading('Persistent update clock / delay 2','持久更新时钟 / 延迟2');matrix('clock')
  c.para(t('1 = update; 0 = keep parameters unchanged.','1表示更新；0表示参数保持。'));bar('counts')
  num('ddpg_return','DDPG mean return / eight seeds','DDPG平均回报 / 八种子');num('td3_return','TD3 mean return / eight seeds','TD3平均回报 / 八种子')
  c.para(t('Similar returns here; two critics add computation.','本例回报接近；双评论家增加计算。'))
  c.heading('Minimum is not a true lower bound','最小值不是真值下界');num('biased_minimum','Minimum of 1.1 and 1.2','1.1与1.2的最小值');num('true_value','True value in this counterexample','反例中的真实价值')
 elif topic=='maximum-entropy-rl':
  c.para(t('Exact two-state task; discount 0.9.','精确两状态任务；折扣0.9。'));c.chart('policy',d['plots']['policy']);bar('values')
  num('hard_value','Optimal plain-reward value / state 0','状态0最优纯奖励价值');num('max_residual','Largest final Bellman residual','最终Bellman残差最大值')
  c.heading('Two zero-valued actions','两个零评分动作');num('zero_scores_value','Soft value at alpha=0.5','alpha=0.5时的软价值')
  c.para(t('Entropy can raise soft value without raising reward.','熵能提高软价值，不等于奖励增加。'))
 else:
  c.para(t('A fixed Gaussian example, separate from training.','固定高斯密度例，与训练结果分开。'));c.chart('density',d['plots']['density'])
  c.para(t('Orange omits the Jacobian; it is not an action density.','橙线漏了Jacobian，不是正确动作密度。'))
  c.heading('Separate temperature update example','另一个温度更新例');bar('temperature')
  c.para(t('Gradient descent moves against this sign.','梯度下降沿图示符号的反方向。'))
  c.heading('Actual training / all eight seeds','真实训练 / 全部八种子');matrix('seeds')
  num('fixed_alpha','Training temperature / fixed','训练温度 / 固定');num('seed_zero_entropy','Seed 0 mean differential entropy','种子0平均微分熵')
  c.para(t('Deterministic uses a grid; other columns sample episodes.','确定性使用网格；其他列为采样回合。'))
  c.para(t('Different objectives and policies; not a ranking.','目标与策略不同，不作排名。'))
 return c.finish()


def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--production',action='store_true');args=ap.parse_args();outputs={}
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic
  outputs[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
  for lang in ('en','zh'):
   for mobile in (False,True):outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
 for path,text in outputs.items():
  if path.exists() and path.read_text()!=text:raise ValueError('Preserve existing figure: '+str(path))
 for path,text in outputs.items():
  path.parent.mkdir(parents=True,exist_ok=True)
  if not path.exists():
   with path.open('x') as f:f.write(text)
 print('Four computed groups, sixteen original SVGs; existing bytes protected.')

if __name__=='__main__':main()
