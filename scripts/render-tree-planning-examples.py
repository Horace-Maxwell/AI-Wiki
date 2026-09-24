"""Original 015e figures computed from actual MDX and SHA-bound full-seed runs."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,math,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
spec=importlib.util.spec_from_file_location('tree_base',R/'scripts/render-knowledge-graph-examples.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('mcts','alphazero','muzero')
TITLES=[('Where to simulate next?','下一次模拟走哪条？'),('Search teaches a policy','让搜索结果成为训练目标'),('A reversed ranking','模型把路线排反了')]

def grid(values,rows,columns,domain):
 return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)

def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError(topic)
 paths=[R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015e/{topic}/{lang}.mdx') for lang in ('en','zh')]
 code=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
 assert len(code[0])==1 and code[0]==code[1]
 program=code[0][0]+'\n';m=types.ModuleType('fig_'+topic);exec(compile(program,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015e-drafts.json').read_text())
 inputs=[P/'program-templates-015e'/f'{topic}.py',P/'manuscripts-015e-initial/all-seeds.json']
 for f in inputs:assert hashlib.sha256(f.read_bytes()).hexdigest()==checkpoint['files'][str(f.relative_to(R))]
 assert program==inputs[0].read_text()
 runs=json.loads(inputs[1].read_text())
 d=dict(programSHA256=hashlib.sha256(program.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),numbers={},bars={},plots={},grids={},scope='Original subtraction games and two-step latent task. SHA-bound actual-MDX runs reused; drawing is not a benchmark replication or a repeated full training run.')
 n,b,g=d['numbers'],d['bars'],d['grids']
 if topic=='mcts':
  rows=runs[topic];d['result']=rows
  g['uct']=grid([[8,.6,.6+math.sqrt(math.log(10)/8)],[2,.3,.3+math.sqrt(math.log(10)/2)]],[('A','A'),('B','B')],[('N','次数'),('Mean','均值'),('UCT','UCT')],[0,8])
  n.update(simulate_action=2,final_action=1)
  g['errors']=grid([[len(next(x for x in rows if x['seed']==seed and x['budget']==budget)['wrong_states']) for budget in (8,32,128)] for seed in range(8)],[(str(i),str(i)) for i in range(8)],[('8 sims','8模拟'),('32 sims','32模拟'),('128 sims','128模拟')],[0,4])
  case=next(x for r in rows if r['seed']==0 and r['budget']==128 for x in r['cases'] if x['stones']==11)
  g['root']=grid([[e['mean']] for e in case['edges']],[(f"Take {e['action']}",f"拿{e['action']}") for e in case['edges']],[('Mean value','价值均值')],[-1,1])
  b['root_visits']=bars([bi('Take 1','拿1'),bi('Take 2','拿2')],[e['visits'] for e in case['edges']],[0,128],bi('Root visit counts / same 128 simulations','根访问次数 / 同128次模拟'),[ORANGE,BLUE])
  n.update(chosen=case['action'],optimal=next(a for a in m.legal(11) if -m.exact_value(11-a)==m.exact_value(11)))
 elif topic=='alphazero':
  rows=runs[topic];d['result']=dict(runs=rows)
  weights={k:v*0 for k,v in m.init(0).items()}
  probs,_,_=m.predict(weights,4);target=[.75,.25]
  _,gradient=m.loss_grad(weights,[(4,target,1.)],decay=0)
  g['targets']=grid([probs.tolist(),target,[30**2/(30**2+10**2),10**2/(30**2+10**2)]],[('Prior','先验'),('tau=1','温度1'),('tau=.5','温度.5')],[('Take 1','拿1'),('Take 2','拿2')],[0,1])
  n['first_logit_gradient']=float(gradient['bp'][0])
  g['errors']=grid([[len(r[t][k]) for t,k in [('before','raw_wrong'),('before','search_wrong'),('after','raw_wrong'),('after','search_wrong')]] for r in rows],[(str(i),str(i)) for i in range(8)],[('Raw 0','前策略'),('Tree 0','前搜索'),('Raw 1','后策略'),('Tree 1','后搜索')],[0,5])
  n.update(games=rows[0]['games'],gradient_steps=rows[0]['gradient_steps'],min_real_moves=min(r['real_moves'] for r in rows),max_real_moves=max(r['real_moves'] for r in rows))
 else:
  rows=runs[topic];d['result']=dict(runs=rows);r=rows[1]
  g['ranking']=grid([[v['real_return'],v['predicted_return']] for v in r['after']['sequences']],[(str(v['actions'][0])+str(v['actions'][1]),str(v['actions'][0])+str(v['actions'][1])) for v in r['after']['sequences']],[('Real','真实'),('Model','模型')],[-1,1])
  b['root_counts']=bars([bi('First action 0','首动作0'),bi('First action 1','首动作1')],r['after']['searches'][0]['counts'],[0,16],bi('Seed 1 / 16 root simulations','种子1 / 根模拟16次'),[BLUE,ORANGE])
  g['returns']=grid([[v['before']['real_return'],v['after']['real_return']] for v in rows],[(str(i),str(i)) for i in range(8)],[('Before','训练前'),('After','训练后')],[-1,1])
  n.update(real_moves=r['real_moves'],simulations=r['training_simulations'],gradient_steps=r['gradient_steps'],best_real_return=max(v['real_return'] for v in r['after']['sequences']))
 return audio.drawing.drawing.clean(d)

def render(topic,d,zh,mobile):
 c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
 desc=t('Original UCT, self-play learning and latent-model counterexample from executed teaching programs.','来自真实教学程序的原创UCT、自博弈学习与潜模型反例。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def num(key,en,cn):c.number(d,key,en,cn)
 def matrix(key):base.matrix(c,key,d['grids'][key])
 if topic=='mcts':
  c.para(t('Separate score example: parent N=10, c=1.','独立分数例：父节点N=10，c=1。'));matrix('uct')
  num('simulate_action','Next simulation / A=1, B=2','下次模拟 / A=1，B=2');num('final_action','Final move by visits / same labels','按访问数落子 / 同上编号')
  c.heading('Actual search / all seeds','实际搜索 / 全部种子');c.para(t('Wrong choices among 12 tested states.','每种子测12状态，表中为错选数。'));matrix('errors')
  c.heading('11 stones / seed 0','11颗石子 / 种子0');shared.draw_bars(c,'root_visits',d['bars']['root_visits']);matrix('root')
  num('chosen','Chosen number to take / 128 simulations','128次模拟后的拿取数');num('optimal','Optimal number / independent oracle','独立最优解的拿取数')
  c.para(t('Finite search still misses this winning move.','有限搜索仍错过了这个获胜动作。'))
 elif topic=='alphazero':
  c.para(t('Separate example: root visits are 30 and 10.','独立例子：根访问数为30与10。'));matrix('targets')
  num('first_logit_gradient','CE logit gradient / prior .5, target .75','CE梯度 / 先验.5，目标.75')
  c.para(t('Gradient descent increases the first logit.','梯度下降会提高第一个logit。'))
  c.heading('Actual training / all seeds','真实训练 / 全部种子');c.para(t('Wrong choices / 12 states; 0 before, 1 after.','12状态错选数；列中前/后指训练。'));matrix('errors')
  num('games','Self-play games per seed','每种子自博弈局数');num('gradient_steps','Minibatch gradient updates','批次梯度更新次数')
  num('min_real_moves','Minimum real moves across seeds','全部种子最少真实动作');num('max_real_moves','Maximum real moves across seeds','全部种子最多真实动作')
  c.para(t('A tiny known-rule game, not chess strength.','已知规则的小型游戏，不是国际象棋棋力。'))
 else:
  c.para(t('Seed 1: two-action sequences; model ranks 11 above 00.','种子1，两动作序列；模型把11排在00前。'));matrix('ranking')
  shared.draw_bars(c,'root_counts',d['bars']['root_counts'])
  num('best_real_return','Best true discounted return','真实最优折扣回报')
  c.heading('Actual returns / all seeds','实际回报 / 全部种子');matrix('returns')
  c.heading('Training budgets / each seed','训练预算 / 每个种子')
  num('real_moves','Real actions','真实动作');num('simulations','Model simulations','模型模拟');num('gradient_steps','Minibatch updates','批次更新')
  c.para(t('Model error survives coverage and correct gradients.','有覆盖、梯度正确，仍可能留有模型误差。'))
 c.para(t('Numeric tables show three significant digits.','数值表格显示三位有效数字。'))
 return c.finish()

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--production',action='store_true');args=ap.parse_args();out={}
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic
  out[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
  for lang in ('en','zh'):
   for mobile in (False,True):out[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
 for file,text in out.items():
  if file.exists() and file.read_text()!=text:raise ValueError('Preserve old diagram: '+str(file))
 for file,text in out.items():
  file.parent.mkdir(parents=True,exist_ok=True)
  if not file.exists():
   with file.open('x') as f:f.write(text)
 print('Three computed groups, twelve SVGs; existing bytes preserved.')
if __name__=='__main__':main()
