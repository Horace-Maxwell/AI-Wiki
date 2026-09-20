"""Compute013f reasoning figures from the actual identical bilingual programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('chain-of-thought','self-consistency','tree-of-thoughts','test-time-compute','process-supervision','verifiable-rewards')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013f/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original finite probability, arithmetic, allocation and verification experiments; no language model, human labels or GPU benchmark.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='chain-of-thought':
  b['joint']=bars([bi(str(v['intermediate'])+' to '+str(v['answer']),str(v['intermediate'])+'到'+str(v['answer'])) for v in r['traces']],[v['probability'] for v in r['traces']],[0,.5],bi('Joint probability / authored paths','联合概率 / 原创路径'),[TEAL,ORANGE,ORANGE,BLUE])
  b['validity']=bars([bi('Correct final answer','最终答案正确'),bi('All steps valid','全部步骤有效')],[r['correct_answer_mass'],r['valid_trace_mass']],[0,.5],bi('Separate checks, different mass','不同检查，对应不同质量'),[BLUE,TEAL])
  n.update(lucky_mass=r['invalid_but_correct_mass'],modal_answer=r['modal_answer'])
 elif topic=='self-consistency':
  rows=r['rows'];p['vote']=plot([v['n'] for v in rows],[series(k,[v[k] for v in rows],en,zh,c) for k,en,zh,c in [('independent','IID plurality','独立众数票',BLUE),('correlated','Shared-shock mixture','共同冲击混合',ORANGE)]],[1,51,0,1],bi('Number of generated paths','生成路径数'),bi('Exact probability of a correct vote','正确投票的精确概率'))
  b['simulation']=bars([bi('Exact / nine draws','精确 / 九次'),bi('Simulation / nine draws','模拟 / 九次')],[rows[3]['independent'],r['simulated_accuracy']],[0,1],bi('Simulation has 20,000 batches','模拟含20,000批'),[BLUE,TEAL])
  n.update(limit=r['correlation_limit'],wrong_mode=r['wrong_modal_accuracy_n51'],rho=r['rho'])
 elif topic=='tree-of-thoughts':
  rows=r['runs'];labels=[bi('b='+str(v['width'])+(' / found' if v['success'] else ' / missed'),'b='+str(v['width'])+(' / 找到' if v['success'] else ' / 未找到')) for v in rows]
  b['cost']=bars(labels,[v['generated'] for v in rows],[0,2000],bi('Successor states generated per parent','按父节点累计生成后继数'),[TEAL if v['success'] else ORANGE for v in rows])
  n.update(dfs_visited=r['exhaustive']['visited'],cards=len(r['cards']),target=r['target'])
 elif topic=='test-time-compute':
  b['allocation']=bars([bi('Uniform','平均分配'),bi('Oracle allocation','已知概率最优'),bi('Reversed estimates','颠倒概率估计'),bi('Probe costs 4','探测花4份')],[v['expected_correct'] for v in r['allocations']],[0,4],bi('Expected solved count / four tasks','期望解题数 / 四题'),[BLUE,TEAL,ORANGE,ORANGE])
  rows=r['serial'];p['revision']=plot([v['n'] for v in rows],[series(k,[v[k] for v in rows],en,zh,c) for k,en,zh,c in [('repairing','Helpful revision','有利修订',TEAL),('damaging','Damaging revision','有害修订',ORANGE),('parallel_oracle','Parallel + oracle','并行加完美验证',BLUE)]],[1,8,0,1],bi('Candidate-count unit / initial plus revisions','候选数单位 / 初始加修订'),bi('Correctness under declared toy models','指定模型下的正确率'))
  n.update(budget=r['budget'],optimum=r['optimal_value'])
 elif topic=='process-supervision':
  rows=r['cases'];labels=[bi('Valid','有效'),bi('Lucky final','碰巧答对'),bi('Wrong final','最终错误')]
  b['process']=bars(labels,[v['process_product'] for v in rows],[0,1],bi('Product of step probabilities','步骤概率乘积'),[TEAL,ORANGE,ORANGE])
  b['outcome']=bars(labels,[v['outcome_probability'] for v in rows],[0,1],bi('Outcome-model probability','结果模型概率'),[TEAL,BLUE,ORANGE])
  n.update(retained=r['retained_steps'],total=r['total_steps'],solutions=r['solution_count'])
 else:
  rows=r['runs'];labels=[bi('Value only','仅数值'),bi('Cards and value','用牌及数值')]
  b['accepted']=bars(labels,[sum(v['rewards']) for v in rows],[0,5],bi('Accepted authored candidates / five','接受的原创候选 / 共五个'),[ORANGE,TEAL])
  b['valid']=bars(labels,[v['valid_probability'] for v in rows],[0,1],bi('Trained probability of a valid solution','训练后有效解的概率'),[ORANGE,TEAL])
  n.update(weak_error=rows[0]['oracle_error'],strict_error=rows[1]['oracle_error'])
 return audio.drawing.drawing.clean(d)
PANELS={
'chain-of-thought':(('Steps and answers differ','步骤与答案不相同'),('Four authored paths separate greedy decoding, joint probability and arithmetic validity.','四条原创路径区分贪心解码、联合概率和算术有效性。'),[('bar','joint','Four possible traces','四条可能轨迹'),('bar','validity','What was checked?','究竟检查了什么？')],[('lucky_mass','Correct final, invalid steps','答案正确但步骤无效'),('modal_answer','Most probable final answer','概率最高的最终答案')],('Greedy gives 18, but the marginal mode is 16. This is a finite table, not a language model.','贪心得18，边缘众数却为16；这是有限表格，不是语言模型。')),
'self-consistency':(('Votes share mistakes','投票也会共享错误'),('The correct category has probability 0.4, versus 0.35 and 0.25. Shared batches repeat one draw.','正确类别概率0.4，其他为0.35和0.25；共享批次重复同一次抽样。'),[('plot','vote','More votes, which model?','更多票，哪种模型？'),('bar','simulation','Check by actual sampling','用实际抽样核对')],[('limit','Shared-model limiting accuracy','共享模型极限准确率'),('wrong_mode','Wrong mode / accuracy at 51','错误众数 / 51票准确率'),('rho','Shared-shock probability','共同冲击概率')],('Normalize equivalent numeric answers before voting. The shared-shock formula is an authored model, not measured LLM correlation.','先归并等价数值再投票；共同冲击公式是原创模型，不是LLM相关性实测。')),
 'tree-of-thoughts':(('A beam can lose the path','搜索束可能丢掉路'),('Make 24 from 1, 3, 4, 6. A heuristic favors values near 24 and can discard the useful fraction 3/4.','用1、3、4、6算24；启发式偏爱接近24的值，可能丢掉有用的3/4。'),[('bar','cost','Width, work and success','宽度、工作量与成功')],[('dfs_visited','Separate DFS / unique visits','另行DFS / 不同访问状态'),('cards','Number of cards','牌数'),('target','Exact target','精确目标')],('Widths 1, 5, 20 fail; 100 and 1000 find 6/(1-3/4). DFS visits and beam generations use different counters. No LM was called.','宽1、5、20失败；100和1000找到6/(1-3/4)。DFS访问与束生成计数不同，未调用LM。')),
 'test-time-compute':(('Spend the next sample','下一次采样花在哪'),('Four tasks share 12 sampling units. Oracle allocation knows success probabilities and assumes perfect selection.','四题共享12份采样单位；参照分配已知成功率，并假定选择完美。'),[('bar','allocation','Count the whole budget','计入全部预算'),('plot','revision','Revision can damage','修订也会破坏')],[('budget','Total sample-unit budget','采样单位总预算'),('optimum','Oracle expected solved count','参照期望解题数')],('Oracle allocation is 2, 3, 6, 1; a four-unit probe leaves only 8. Revision and parallel curves use different declared toy assumptions.','最优分配2、3、6、1；探测花4份后只剩8份。修订与并行曲线采用分别声明的模型假设。')),
 'process-supervision':(('Right result, wrong steps','结果正确，步骤错误'),('Two logistic models receive oracle arithmetic residuals. They illustrate label placement, not learned mathematical reasoning.','两个逻辑模型输入算术真值残差；展示标签位置，不表示学会数学推理。'),[('bar','process','Score the stated steps','给陈述步骤评分'),('bar','outcome','Score the final result','给最终结果评分')],[('retained','Steps retained for training','保留训练步骤'),('total','All authored steps','全部原创步骤'),('solutions','Authored solutions','原创解答数')],('The first error is labeled, later steps are censored. Product scores are not automatically calibrated probabilities of a valid proof.','首错有标签，之后截断；乘积分数不会自动成为有效证明的校准概率。')),
 'verifiable-rewards':(('Reward the actual task','奖励真正的任务'),('Value-only checking accepts 24 and 6*4. Exact card usage rejects both shortcuts.','只看数值会接受24和6*4，精确用牌条件拒绝这两个捷径。'),[('bar','accepted','Which candidates pass?','哪些候选通过？'),('bar','valid','What does the policy learn?','策略学到了什么？')],[('weak_error','Finite-step error / weak','有限步误差 / 弱检查'),('strict_error','Finite-step error / strict','有限步误差 / 严格检查')],('The policy trains on five authored expressions. The bounded AST interpreter never executes candidate code; this is not GRPO training.','策略训练于五个原创表达式。有界AST解释器不执行候选代码；这不是GRPO训练。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的有限推理与验证计算；没有语言模型实验。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Finite reasoning and verification computations from the article program; no language-model experiment.')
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
