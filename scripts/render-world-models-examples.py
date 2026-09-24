"""Original world-model figures from actual MDX and SHA-bound all-seed outputs."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
s=importlib.util.spec_from_file_location('world_base',R/'scripts/render-knowledge-graph-examples.py');base=importlib.util.module_from_spec(s);s.loader.exec_module(base)
audio=base.audio;bi=base.bi
TOPICS=('world-models',)
def grid(values,rows,columns,domain):return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError(topic)
 paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015f/{topic}/{l}.mdx') for l in ('en','zh')]
 codes=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths];assert len(codes[0])==1 and codes[0]==codes[1]
 program=codes[0][0]+'\n';m=types.ModuleType(topic);exec(compile(program,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015f-drafts.json').read_text());inputs=[P/'program-templates-015f/world-models.py',P/'manuscripts-015f-initial/all-seeds.json']
 for p in inputs:assert hashlib.sha256(p.read_bytes()).hexdigest()==checkpoint['files'][str(p.relative_to(R))]
 assert program==inputs[0].read_text();rows=json.loads(inputs[1].read_text())[topic]
 d=dict(programSHA256=hashlib.sha256(program.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),result=dict(runs=rows),numbers={},bars={},plots={},grids={},scope='Original linear cart with learned PCA/dynamics/reward and imagined controller search; recorded full runs reused, not a paper benchmark or new training run.')
 g=d['grids'];state=m.np.array([[-.5,0],[.5,0]]);nxt,_=m.real_step(state,m.np.zeros(2))
 g['aliasing']=grid([[state[i,0],state[i,1],nxt[i,1]] for i in range(2)],[('Right','向右'),('Left','向左')],[('Past x','前位置'),('Now x','现位置'),('Next x','后位置')],[-.5,.5])
 r=rows[0];g['errors']=grid([[v['heldout'][k] for k in ('reconstruction_rmse','next_observation_rmse','reward_rmse')] for v in r['variants']],[('1D','一维'),('2D','二维')],[('Recon','重构'),('Next','下一帧'),('Reward','奖励')],[0,.5])
 g['returns']=grid([[x['variants'][0]['evaluation_real_mean'],x['variants'][1]['evaluation_real_mean'],x['variants'][0]['zero_action_real_mean']] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('1D','一维'),('2D','二维'),('Zero','零动作')],[-30,0])
 g['transfer']=grid([[v['evaluation_dream_mean'],v['evaluation_real_mean']] for v in r['variants']],[('1D','一维'),('2D','二维')],[('Imagined','想象'),('Real','真实')],[-6,0])
 d['numbers'].update(training_queries=r['training_queries'],heldout_queries=r['heldout_queries'],model_steps=r['variants'][0]['model_transitions'],eval_model_steps=r['evaluation_episodes']*r['horizon'],eval_real_steps=2*r['evaluation_episodes']*r['horizon'])
 return audio.drawing.drawing.clean(d)
def render(topic,d,zh,mobile):
 c=audio.AudioFigure(360 if mobile else 640,'丢掉了什么信息？' if zh else 'What was lost?',zh);t=c.choose
 desc=t('Original measured representation loss and real transfer of controllers trained inside a linear world model.','原创线性世界模型中测得的表示损失，以及模型内训练控制器的真实迁移。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def matrix(key):base.matrix(c,key,d['grids'][key])
 c.para(t('Same current position; different next positions with zero action.','当前位置相同；零动作后的下一位置不同。'));matrix('aliasing')
 c.heading('Prediction / seed 0','预测误差 / 种子0');c.para(t('Held-out RMSE, not training reconstruction alone.','留出数据RMSE，不只看训练重构。'));matrix('errors')
 c.heading('Real returns / all seeds','真实回报 / 全部种子');c.para(t('Less negative is better. Same 32 initial states within each seed.','越接近零越好；每种子内共享32个起点。'));matrix('returns')
 c.heading('Transfer / seed 0','迁移对照 / 种子0');matrix('transfer');c.para(t('1D can overestimate or underestimate across seeds. 2D is exactly representable here.','各种子中一维模型可能高估或低估；本任务二维可精确表示。'))
 c.heading('Separate budgets','分开记录预算')
 for k,en,cn in [('training_queries','Shared training queries','共用训练查询'),('heldout_queries','Shared held-out queries','共用留出查询'),('model_steps','Training model steps / dimension','每维训练模型步'),('eval_model_steps','Model evaluation steps / dimension','每维模型评价步'),('eval_real_steps','Real policy+baseline steps / dimension','每维策略与基线真实评价步')]:c.number(d,k,en,cn)
 c.para(t('Tables show three significant digits; tiny errors remain visible. Linear teaching task, not a Dreamer benchmark.','表格保留三位有效数字，微小误差不假装为零。这是线性教学任务，不是Dreamer基准。'))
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
 print('One computed group,4SVGs; original assets preserved.')
if __name__=='__main__':main()
