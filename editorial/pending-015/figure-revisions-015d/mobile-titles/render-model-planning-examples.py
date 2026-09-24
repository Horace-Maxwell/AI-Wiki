"""Original 015d figures; actual MDX programs and SHA-bound full-seed evidence."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
spec=importlib.util.spec_from_file_location('planning_base',R/'scripts/render-knowledge-graph-examples.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared,bi,bars,plot,series=base.audio,base.shared,base.bi,base.bars,base.plot,base.series
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('model-based-rl','dyna')
TITLES=[('Planning with an imperfect map','用不完美的地图规划'),('Reuse experience, count computation','复用经验，也计算成本')]

def grid(values,rows,columns,domain):
 return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)

def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError(topic)
 paths=[R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015d/{topic}/{lang}.mdx') for lang in ('en','zh')]
 code=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths]
 assert len(code[0])==1 and code[0]==code[1]
 program=code[0][0]+'\n';m=types.ModuleType('figure_'+topic.replace('-','_'));exec(compile(program,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015d-drafts.json').read_text())
 inputs=[P/'program-templates-015d'/f'{topic}.py',P/'manuscripts-015d-initial/all-seeds.json']
 for f in inputs:assert hashlib.sha256(f.read_bytes()).hexdigest()==checkpoint['files'][str(f.relative_to(R))]
 assert program==inputs[0].read_text()
 runs=json.loads(inputs[1].read_text())
 d=dict(programSHA256=hashlib.sha256(program.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),numbers={},bars={},plots={},grids={},scope='Original finite teaching tasks. Cached actual-MDX runs are SHA-bound, not rerun by drawing; not a benchmark replication.')
 n,b,p,g=d['numbers'],d['bars'],d['plots'],d['grids']
 if topic=='model-based-rl':
  r=runs['model'];d['result']=r
  b['prediction_error']=bars([bi('8 queries','8次查询'),bi('40 queries','40次查询'),bi('400 queries','400次查询')],[sum(abs(v['model_value']-v['true_policy_value']) for v in r['rows'] if v['n']==k)/8 for k in (2,10,100)],[0,.2],bi('Mean absolute start-value error / 8 seeds','起点价值平均绝对误差 / 8种子'),[ORANGE,BLUE,TEAL])
  g['wrong']=grid([[sum(v['regret']>1e-8 for v in r['rows'] if v['n']==k),4*k] for k in (2,10,100)],[('N=2','N=2'),('N=10','N=10'),('N=100','N=100')],[('Wrong / 8','选错/8'),('Queries','查询数')],[0,400])
  steps=list(range(0,101,5))
  p['survival']=plot(steps,[series('true',[.99**t for t in steps],'True survival','真实存活',BLUE),series('model',[1.0]*len(steps),'Model survival','模型存活',ORANGE)],[0,100,0,1.05],bi('Steps / separate counterexample','步数 / 另一个反例'),bi('Survival probability','存活概率'))
  n.update(optimal_start=m.evaluate_two_state([1,1,0])[0],true_survival_value=1/(1-.99*.99),model_survival_value=1/(1-.99))
 else:
  runs=runs['dyna'];d['result']=runs
  checkpoints=[500,1000,1500,2000,2500,3000]
  curves=[]
  for k,color in zip((0,5,20),(ORANGE,BLUE,TEAL)):
   subset=[r for r in runs if r['planning_steps']==k]
   curves.append(series('planning-'+str(k),[sum(r['snapshots'][i]['successes'] for r in subset)/8 for i in range(6)],f'n = {k}',f'n = {k}',color))
  p['completions']=plot(checkpoints,curves,[500,3000,0,240],bi('Real training steps','真实训练动作'),bi('Mean completed episodes / 8 seeds','平均完成回合 / 8种子'))
  b['computation']=bars([bi('n = 0','n = 0'),bi('n = 5','n = 5'),bi('n = 20','n = 20')],[0,15000,60000],[0,65000],bi('Model backups / same 3000 real actions','模型备份 / 同为3000真实动作'),[ORANGE,BLUE,TEAL])
  g['seeds']=grid([[next(r['successes'] for r in runs if r['seed']==seed and r['planning_steps']==k) for k in (0,5,20)] for seed in range(8)],[(str(i),str(i)) for i in range(8)],[('n=0','n=0'),('n=5','n=5'),('n=20','n=20')],[0,250])
  d['maze']=dict(width=m.WIDTH,height=m.HEIGHT,walls=sorted(m.WALLS),route=runs[0]['final_route']['route'])
  n.update(real_actions=3000,route_length=runs[0]['final_route']['steps'])
 return audio.drawing.drawing.clean(d)

def maze(c,record):
 cell=(c.w-48)/5;left=24;top=c.y
 for y in range(4):
  for x in range(5):
   wall=[x,y] in record['walls'];fill='#35445e' if wall else '#eef3fa'
   c.parts.append(f'<rect data-maze-cell="{x}:{y}" data-wall="{str(wall).lower()}" x="{left+x*cell}" y="{top+y*cell}" width="{cell}" height="{cell}" fill="{fill}" stroke="white"/>')
 route=record['route'];points=' '.join(f'{left+(x+.5)*cell},{top+(y+.5)*cell}' for x,y in route)
 c.parts.append(f'<polyline data-maze-route="true" points="{points}" fill="none" stroke="{TEAL}" stroke-width="4"/>')
 for (x,y),label in [(route[0],'S'),(route[-1],'G')]:
  c.text(left+(x+.5)*cell,top+(y+.5)*cell+5,label,'mono','middle')
 c.y=top+4*cell+24
 c.para(c.choose('S: start; G: goal; dark cells: walls.','S为起点；G为终点；深色格为墙。'))

def render(topic,d,zh,mobile):
 c=audio.AudioFigure(360 if mobile else 640,TITLES[TOPICS.index(topic)][zh],zh);t=c.choose
 desc=t('Original finite-model planning and Dyna maze calculations, with separate real and model budgets.','原创有限模型规划与Dyna迷宫计算，分别记录真实与模拟预算。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def num(key,en,cn):c.number(d,key,en,cn)
 def bar(key):shared.draw_bars(c,key,d['bars'][key])
 if topic=='model-based-rl':
  c.para(t('Three states; two actions; discount 0.9.','三状态，两动作，折扣0.9。'))
  num('optimal_start','True optimal start value','真实最优起点价值')
  bar('prediction_error');base.matrix(c,'wrong',d['grids']['wrong'])
  c.para(t('N queries per nonterminal pair; four pairs.','每非终止状态动作对查询N次，共四对。'))
  c.para(t('More data need not improve every seed.','增加数据不保证每个种子都改善。'))
  c.heading('Repeated model error','反复使用模型误差');c.chart('survival',d['plots']['survival'])
  num('true_survival_value','True value / discount 0.99','真实价值 / 折扣0.99')
  num('model_survival_value','Model value / discount 0.99','模型价值 / 折扣0.99')
  c.para(t('A small planning residual does not validate the model.','规划残差小，不等于模型正确。'))
 else:
  c.para(t('Greedy route / seed 0, n = 0, after training.','训练后贪心路线 / 种子0，n=0。'));maze(c,d['maze'])
  num('route_length','Final greedy path length / all runs','最终贪心长度 / 全部实验')
  c.chart('completions',d['plots']['completions']);num('real_actions','Real training actions / each run','每次真实训练动作');bar('computation')
  c.heading('All seeds / completed episodes','全部种子 / 完成回合');base.matrix(c,'seeds',d['grids']['seeds'])
  c.para(t('First reward arrives at the same step for each seed.','各种子第一次奖励步数在三组完全相同。'))
  c.para(t('Extra simulation is computation, not new observation.','额外模拟增加计算，不增加真实观测。'))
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
 print('Two computed groups, eight original SVGs; existing bytes protected.')

if __name__=='__main__':main()
