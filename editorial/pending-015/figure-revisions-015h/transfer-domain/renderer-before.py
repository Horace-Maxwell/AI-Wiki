"""Original imitation/inverse-reward figures from actual MDX and bound full-seed runs."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
s=importlib.util.spec_from_file_location('imitation_base',R/'scripts/render-knowledge-graph-examples.py');base=importlib.util.module_from_spec(s);s.loader.exec_module(base)
audio,bi=base.audio,base.bi
TOPICS=('imitation-learning','inverse-rl')
def grid(values,rows,columns,domain):return dict(values=values,rows=[bi(*x) for x in rows],columns=[bi(*x) for x in columns],domain=domain)
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError(topic)
 paths=[R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-015/drafts-015h/{topic}/{l}.mdx') for l in ('en','zh')]
 codes=[re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S) for p in paths];assert len(codes[0])==1 and codes[0]==codes[1]
 program=codes[0][0]+'\n';m=types.ModuleType(topic);exec(compile(program,str(paths[0]),'exec'),m.__dict__)
 checkpoint=json.loads((P/'checkpoint-015h-drafts-complete.json').read_text());inputs=[P/f'program-templates-015h/{topic}.py',P/'manuscripts-015h-initial/all-seeds.json']
 for p in inputs:assert hashlib.sha256(p.read_bytes()).hexdigest()==checkpoint['files'][str(p.relative_to(R))]
 assert program==inputs[0].read_text();all_runs=json.loads(inputs[1].read_text());rows=all_runs[topic]
 d=dict(programSHA256=hashlib.sha256(program.encode()).hexdigest(),runEvidenceSHA256=hashlib.sha256(inputs[1].read_bytes()).hexdigest(),result=dict(runs=rows),numbers={},bars={},plots={},grids={},scope='Original finite recovery and deterministic-route tasks. Actual MDX full-seed results reused, not a new run or paper benchmark reproduction.')
 g,n=d['grids'],d['numbers'];r=rows[0]
 if topic=='imitation-learning':
  g['costs']=grid([[x[k]['cost'] for k in ('bc','dagger','expert_augmented','expert')] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('BC','BC'),('DAg','DAg'),('More E','增专家'),('Expert','专家')],[0,7])
  g['rounds']=grid([[x['dagger']['cost'],x['expert_augmented']['cost']] for x in r['curve']],[(str(x['round']),str(x['round'])) for x in r['curve']],[('DAgger','DAgger'),('More expert','增专家')],[0,7])
  initial=r['initial_trace'];train_error=sum(r['initial_policy'][x['state'][0]][x['state'][1]]!=x['label'] for x in initial)/len(initial)
  g['errors']=grid([[train_error,r['bc']['learner_distribution_error']],[r['known_training_error'],r['dagger']['learner_distribution_error']]],[('BC','BC'),('DAgger','DAgger')],[('Training','训练'),('Own states','自身访问')],[0,.4])
  n.update(labels_per_arm=r['final_labels'],shared_labels=r['initial_labels'],unique_queries=2*r['final_labels']-r['initial_labels'],fitting_rows=r['initial_labels']+sum(x['labels'] for x in r['curve']))
 else:
  labels=[(''.join(map(str,a)),''.join(map(str,a))) for a in r['actions']]
  g['features']=grid(r['features'],labels,[('Shade','遮阴'),('Crowd','拥挤'),('Steps','步数')],[0,2])
  g['probabilities']=grid([[p,q] for p,q in zip(r['true_probabilities'],r['estimated_probabilities'])],labels,[('True','真实'),('Fit','拟合')],[0,1])
  g['transfer']=grid([[sum(x['fit']['weights'][:2]),x['transfer_regret']] for x in rows],[(str(x['seed']),str(x['seed'])) for x in rows],[('Weight sum','权重和'),('Regret','遗憾')],[-.2,.5])
  n.update(demonstrations=r['demonstrations'],heldout=r['heldout_demonstrations'],gradient_steps=r['fit']['gradient_steps'],fixed_constant=r['fit']['weights'][2])
 return audio.drawing.drawing.clean(d)
def render(topic,d,zh,mobile):
 title=('学会修正偏离' if zh else 'Learning to recover') if topic=='imitation-learning' else ('选择没有说出的事' if zh else 'What choices leave unknown')
 c=audio.AudioFigure(360 if mobile else 640,title,zh);t=c.choose
 desc=t('Original computed imitation and inverse-reward learning with retained failures.','原创模仿与逆奖励学习计算，保留未成功的运行。')
 c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
 def matrix(k):base.matrix(c,k,d['grids'][k])
 def num(k,en,cn):c.number(d,k,en,cn)
 if topic=='imitation-learning':
  c.para(t('Expected off-lane steps out of16; lower is better. All eight seeds.','16步内预计偏离步数，越低越好；全部八种子。'));matrix('costs')
  c.heading('Same queries, different visits','同样查询，不同访问');c.para(t('Seed0. More E adds expert trajectories at the same query budget.','种子0；增专家基线在同查询预算增加纯专家轨迹。'));matrix('rounds')
  c.heading('Zero training error can drift','训练零错仍会偏离');c.para(t('Seed0 action error: finite labels versus the policy’s own state distribution.','种子0动作错率：有限训练标签与策略自身状态分布。'));matrix('errors')
  num('labels_per_arm','Labels and transitions / arm','每臂标签与转移');num('shared_labels','Shared initial labels','共享初始标签');num('unique_queries','Actual queries / both arms','两臂实际查询');num('fitting_rows','Rows scanned during all fits / arm','每臂全部拟合扫描行数')
  c.para(t('DAgger still queries every visited state. Final policies, no evaluation selection.','DAgger仍标注每个访问状态；返回末轮，不以评价选策略。'))
 else:
  c.para(t('Four original two-step routes. Features add along edges.','四条原创两步路线，沿边累加特征。'));matrix('features')
  c.heading('Route probabilities / seed0','路线概率 / 种子0');matrix('probabilities')
  c.heading('A small error can change a route','小误差也会改路线');c.para(t('Changed-map route01 beats11 only when the two fitted weights sum positive.','改图后，两拟合权重之和为正才选01胜过11。'));matrix('transfer')
  num('demonstrations','Training demonstrations','训练示范');num('heldout','Independent held-out demonstrations','独立留出示范');num('gradient_steps','Fixed gradient steps','固定梯度步数');num('fixed_constant','Constant fixed by convention','按约定固定常数')
  c.para(t('Equal route lengths leave the constant unidentified. Seeds1,5,7 fail transfer.','等长路线无法识别常数；种子1、5、7迁移失败。'))
 c.para(t('Tables show three significant digits. Synthetic tasks, not paper benchmarks.','表格保留三位有效数字；合成任务，非论文基准。'))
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
