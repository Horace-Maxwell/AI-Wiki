"""Compute four 013c figures from the identical complete bilingual programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('training_figures',R/'scripts/render-training-data-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('speculative-decoding','sampling-temperature','top-k-top-p','decoding-constraints')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013c/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original finite distributions and three-token Markov models; no language-model quality or hardware benchmark.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 labels=[bi('Token 0','词元0'),bi('Token 1','词元1'),bi('Token 2','词元2')]
 if topic=='speculative-decoding':
  b['accepted']=bars(labels,r['accepted_mass'],[0,.5],bi('Accepted probability mass / sum 0.7','接受的概率质量 / 和为0.7'))
  b['repaired']=bars(labels,r['exact_one_step'],[0,.5],bi('After adding rejection mass / sum 1','补回拒绝质量后 / 和为1'))
  p['gain']=plot([v['gamma'] for v in r['gain']],[series('gain',[v['value'] for v in r['gain']],'Ideal cost ratio','理想成本比')],[1,8,1.4,2.1],bi('Draft length / iid acceptance 0.7','草稿长 / iid接受概率0.7'),bi('Modeled speed ratio / draft cost 0.1','假想速度比 / 草稿成本0.1'))
  n.update(acceptance=r['acceptance'],residual_token0=r['residual'][0],mean_iterations=r['iterations_per_four_tokens'])
 elif topic=='sampling-temperature':
  rows=r['results'];x=[v['temperature'] for v in rows]
  p['probabilities']=plot(x,[series('token'+str(i),[v['probabilities'][i] for v in rows],f'Token {i}',f'词元{i}',c) for i,c in enumerate([BLUE,TEAL,ORANGE])],[.25,4,0,1],bi('Temperature / fixed logits log(6,3,1)','温度 / 固定logit为log(6,3,1)'),bi('Probability / token 1 is the reference','概率 / 词元1为参考答案'))
  p['entropy']=plot(x,[series('entropy',[v['entropy'] for v in rows],'Entropy / nats','熵 / nat')],[.25,4,0,1.2],bi('Temperature / fixed vocabulary','温度 / 固定词表'),bi('Entropy / not an accuracy score','熵 / 不是准确率'))
  b['ties']=bars(labels,r['tied_zero_limit'],[0,1],bi('Zero-temperature limit / logits 2,2,0','零温极限 / logit为2、2、0'))
  n.update(correct_at_half=rows[1]['correct_token_probability'],correct_at_one=rows[2]['correct_token_probability'],argmax=r['deterministic_argmax'])
 elif topic=='top-k-top-p':
  flat,peaked=r['contexts'];b['counts']=bars([bi('Flat / top-2','平坦 / top-2'),bi('Flat / nucleus 0.8','平坦 / 核阈值0.8'),bi('Peaked / top-2','尖锐 / top-2'),bi('Peaked / nucleus 0.8','尖锐 / 核阈值0.8')],[len(flat['top_k_ids']),len(flat['top_p_ids']),len(peaked['top_k_ids']),len(peaked['top_p_ids'])],[0,4],bi('Number of retained candidate indices','保留候选下标数'),[BLUE,TEAL,BLUE,TEAL])
  b['temperature_first']=bars(labels,r['temperature_then_nucleus']['probabilities'],[0,1],bi('Temperature 0.5 then nucleus 0.6','先温度0.5，再核阈值0.6'))
  b['nucleus_first']=bars(labels,r['nucleus_then_temperature']['probabilities'],[0,1],bi('Nucleus 0.6 then temperature 0.5','先核阈值0.6，再温度0.5'))
  n.update(crossing_first=r['crossing_example'][0],crossing_second=r['crossing_example'][1],tie_second=r['tied_k_ids'][1])
 else:
  b['sequences']=bars([bi(''.join(v['tokens']),''.join(v['tokens'])) for v in r['valid_sequences']],[v['probability'] for v in r['valid_sequences']],[0,.25],bi('Original probability / six valid outputs','原概率 / 六条合法输出'))
  labels=[bi('A','A'),bi('B','B'),bi('X','X')]
  b['local']=bars(labels,r['local_feasible_first'],[0,1],bi('First token / local feasibility only','首词元 / 只按局部可行性'))
  b['conditional']=bars(labels,r['global_conditional_first'],[0,1],bi('First token / condition on final validity','首词元 / 条件为最终合法'))
  n.update(valid_mass=r['valid_mass'],global_beam=r['global_beam']['probability'],banked_beam=r['banked_beam']['probability'])
 return audio.drawing.drawing.clean(d)
PANELS={
'speculative-decoding':(('Repair the missing mass','补回缺少的概率质量'),('Three tokens: target (0.5,0.3,0.2), draft (0.2,0.5,0.3). Accept overlap, then correct the remainder.','三个词元：目标(0.5,0.3,0.2)，草稿(0.2,0.5,0.3)。接受重叠，再校正剩余部分。'),[('bar','accepted','Acceptance is not enough','只有接受还不够'),('bar','repaired','Restore the target','恢复目标分布'),('plot','gain','Longer is not always faster','更长不一定更快')],[('acceptance','Total acceptance probability','总接受概率'),('residual_token0','Residual probability on token 0','剩余分布中词元0概率'),('mean_iterations','Markov iterations / four tokens','马尔可夫例子的四词元迭代数')],('The curve assumes iid acceptance and constant target latency. The Markov iteration count is a separate experiment, not GPU speed.','曲线假设iid接受及固定目标延迟；马尔可夫迭代数属于另一实验，不是GPU速度。')),
'sampling-temperature':(('Sharper can be wrong','更尖锐，也可能更错'),('The reference answer is token 1, while token 0 has the highest logit. Lowering temperature favors the wrong token.','参考答案是词元1，但词元0的logit最高；降温更偏向错误词元。'),[('plot','probabilities','Track each probability','逐项跟踪概率'),('plot','entropy','Spread is not correctness','分散程度不是正确性'),('bar','ties','A tied zero limit','并列的零温极限')],[('correct_at_half','Correct token / temperature 0.5','正确词元 / 温度0.5'),('correct_at_one','Correct token / temperature 1','正确词元 / 温度1'),('argmax','First-index argmax / tied case','并列时优先首下标的argmax')],('Curves join five evaluated temperatures. Logits and support are fixed; the tie example has different logits (2,2,0).','曲线连接五个实际计算温度；logit及支持集固定。并列例另用(2,2,0)。')),
'top-k-top-p':(('Count or probability?','按数量，还是按概率？'),('Flat and peaked contexts need different nucleus sizes. Then compare two orders on (0.5,0.3,0.2).','平坦与尖锐上下文需要不同核大小；再对(0.5,0.3,0.2)比较两种顺序。'),[('bar','counts','Adapt the candidate count','让候选数随分布变化'),('bar','temperature_first','Temperature first','先调温'),('bar','nucleus_first','Nucleus first','先截断')],[('crossing_first','Crossing example / first probability','跨阈值例 / 第一项概率'),('crossing_second','Crossing example / second probability','跨阈值例 / 第二项概率'),('tie_second','Top-2 tie / retained second index','top-2平局 / 留下的第二下标')],('Crossing example: (0.6,0.25,0.15), cutoff 0.7. Exact-size top-k breaks ties by token index.','跨阈值例：(0.6,0.25,0.15)，阈值0.7；固定大小top-k按词元下标打破平局。')),
'decoding-constraints':(('Valid is not optimal','合法，不一定最优'),('Three tokens from A,B,X must contain contiguous AB. Enumerate all valid completions before judging a search.','从A、B、X生成三个词元，必须含连续AB；先穷举合法完成，再判断搜索。'),[('bar','sequences','Six legal completions','六条合法完成'),('bar','local','Possible is a yes-no test','可行性只问能不能'),('bar','conditional','Count future probability','计入未来概率质量')],[('valid_mass','Probability of a valid completion','合法完成的总概率'),('global_beam','One global slot / XAB probability','全局一槽 / XAB概率'),('banked_beam','One slot per state / ABX probability','每状态一槽 / ABX概率')],('Per-state beams use more total slots here. Matching the optimum in this example proves no general optimality; this is not full GBS or DBA.','每状态分配在这里用了更多总槽位；本例匹配最优不证明普遍最优，也不是完整GBS或DBA。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的有限分布与马尔可夫计算；不是真实语言模型质量或硬件基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Finite-distribution and Markov calculations from the article; no language-model or hardware benchmark.')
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
