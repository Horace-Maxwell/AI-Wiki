"""Compute seven012i bilingual figures from the actual paired MDX programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('position_figures',R/'scripts/render-position-models-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
shared=base.shared;audio=base.audio;BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
bi,plot,series,bars,matrix=base.bi,base.plot,base.series,base.bars,base.matrix
TOPICS=('encoder-decoder-llm','bert','gpt','t5','pretraining-objectives','next-token-prediction','masked-language-modeling')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012i/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},tokens={},scope='Original small calculations from the actual MDX; no pretrained language-model benchmark.')
 r,n,p,b,g=d['result'],d['numbers'],d['plots'],d['bars'],d['grids']
 if topic=='encoder-decoder-llm':
  g['attention']=matrix(r['attention'],['0','1'],['0','1'],1,bi('Source positions / columns','源位置 / 列'),bi('Target requests / rows','目标请求 / 行'))
  trace=np.array(r['trace']);gap=trace[:,1]-r['entropy_floor'];assert (gap>0).all()
  p['fit']=plot(trace[:,0],[series('excess',np.log10(gap),'Log10 excess loss','超额损失的log10')],[0,1200,-4,0],bi('Gradient steps / three parameters','梯度步 / 三个参数'),bi('Log10(loss minus entropy floor)','log10（损失减熵下界）'))
  n.update(loss=trace[-1,1],floor=r['entropy_floor'],baseline=r['constant_baseline'],change=r['source_change'])
 elif topic=='bert':
  original=np.array(r['original']);values=np.array(r['corrupted']);selected=np.array(r['labels'])>=0
  counts=[int(np.sum(selected & (values==10))),int(np.sum(selected & (values!=10) & (values!=original))),int(np.sum(selected & (values==original)))]
  b['outcomes']=bars([bi('Explicit MASK','显式MASK'),bi('Changed ordinary token','改变的普通词元'),bi('Unchanged selected token','选中但结果不变')],counts,[0,max(4,r['selected'])],bi('Observed selected positions / seed 23','实际选中位置数 / 种子23'))
  g['nsp']=matrix(r['nsp_posterior'],['0','1'],['0','1'],1,bi('Topic B / columns','主题B / 列'),bi('Topic A / rows; P(actual next | topics)','主题A / 行；真实下一段的后验'))
  b['rates']=bars([bi('Selected / eligible','选中 / 可选'),bi('Explicit MASK / eligible','显式MASK / 可选'),bi('Unchanged / selected, V=10','不变 / 选中，V=10')],[r['population_selected_rate'],r['population_mask_rate'],r['selected_unchanged_probability']],[0,.2],bi('Population probabilities / denominators differ','总体概率 / 分母不同'),[BLUE,TEAL,ORANGE])
  n.update(selected=r['selected'],nsp_accuracy=r['nsp_bayes_accuracy'],nsp_loss=r['nsp_minimum_loss'])
 elif topic=='gpt':
  pre=np.array(r['pretraining_trace']);fine=np.array(r['fine_tuning_trace'])
  p['weights']=plot(pre[:,0],[series('pre',pre[:,2],'Identity training','保持原值训练'),series('fine',fine[:,2],'Inversion adaptation','取反适配',ORANGE)],[0,300,-2.5,2.5],bi('Steps within each stage','各阶段内的步数'),bi('Single logistic weight','单个逻辑权重'))
  p['context']=plot(range(3),[series('prediction',r['conditioning_predictions'],'P(label 1 | query 0)','P（标签1 | 查询0）',TEAL)],[0,2,0,1],bi('Inversion demonstrations / fixed Bayes rules','取反示例数 / 固定Bayes规则'),bi('Predictive probability','预测概率'))
  n.update(before=r['target_loss_before'],after=r['target_loss_after'],posterior=r['posterior_inverted'])
 elif topic=='t5':
  d['tokens']={k:r[k] for k in ['original','source','target','recovered']}
  b['lengths']=bars([bi('Original','原序列'),bi('Encoder source','编码器源'),bi('Decoder target','解码器目标')],[len(r['original']),r['lengths']['source'],r['lengths']['target']],[0,8],bi('Token counts / EOS and padding excluded','词元数 / 不含EOS和填充'),[BLUE,TEAL,ORANGE])
  n.update(source500=r['paper_example_lengths']['source'],target500=r['paper_example_lengths']['target'],total500=r['paper_example_lengths']['total'])
 elif topic=='pretraining-objectives':
  b['ar']=bars([bi('A | nothing','A | 无信息'),bi('B | A','B | A'),bi('C | A,B','C | A,B')],r['autoregressive_terms'],[0,.75],bi('Conditional entropy / nats per bit','条件熵 / 每bit的nat'),[BLUE,BLUE,TEAL])
  b['single']=bars([bi('A | B,C','A | B,C'),bi('B | A,C','B | A,C'),bi('C | A,B','C | A,B')],r['single_mask_terms'],[0,.75],bi('Conditional entropy / different visible evidence','条件熵 / 可见证据不同'),[TEAL]*3)
  b['pair']=bars([bi('Independent missing bits','独立预测缺失两bit'),bi('Joint missing pair','联合预测缺失二元组')],[r['two_missing_independent_total'],r['two_missing_joint_total']],[0,1.5],bi('Given A / total nats for B and C','给定A / B与C的总nat'),[ORANGE,BLUE])
  n.update(ar_average=r['autoregressive_per_token'],joint_per_bit=r['two_missing_joint_per_token'],gap=r['independent_extra_nats'])
 elif topic=='next-token-prediction':
  g['mask']=matrix(r['document_mask'],list(range(6)),list(range(6)),1,bi('Input positions / documents 0..1 and 2..5','输入位置 / 两文档范围0至1、2至5'),bi('Query positions / rows','query位置 / 行'))
  p['mass']=plot(range(7),[series('mass',r['completed_mass'],'Completed probability mass','已结束的概率质量')],[0,6,0,1],bi('Maximum content-token count','内容词元数量上限'),bi('Mass includes empty output','质量包含空输出'))
  b['averages']=bars([bi('Token-weighted mean','词元加权平均'),bi('Equal-document mean','文档等权平均')],[r['evaluation']['token_mean'],r['evaluation']['document_mean']],[0,1.6],bi('Nats / EOS contributes targets','nat / EOS计入目标'),[BLUE,ORANGE])
  n.update(edges=r['cross_document_edges'],targets=r['evaluation']['tokens'],ppl=r['evaluation']['perplexity'])
 else:
  for key,values in [('joint',r['joint']),('normalized',r['normalized_pll'])]:g[key]=matrix(values,['0','1'],['0','1'],.5,bi('Second piece B / columns','第二词片B / 列'),bi('First piece A / rows','第一词片A / 行'))
  b['ppl']=bars([bi('Single-piece mask / pieces','单词片掩码 / 按词片'),bi('Single-piece mask / words','单词片掩码 / 按词'),bi('Both hidden independently / pieces','双片独立预测 / 按词片')],[r['token_pseudo_perplexity'],r['word_pseudo_perplexity'],r['whole_mask_token_pseudo_perplexity']],[0,2.5],bi('Pseudo-perplexity / units and evidence differ','伪困惑度 / 单位与证据不同'),[BLUE,ORANGE,TEAL])
  n.update(mass=r['pseudo_mass'],before=r['before_winner'],after=r['after_winner'])
 return audio.drawing.drawing.clean(d)

PANELS={
'encoder-decoder-llm':(('Read the other position','读取另一个位置'),('Four binary source pairs, identity encoder and three trained readout scalars. Direct lookup already solves this task.','四种二元源输入、恒等编码器、三个训练标量；直接查表已能解决任务。'),[('matrix','attention','What each query reads','每个query读取哪里'),('plot','fit','Keep the remaining error','保留剩余误差')],[('loss','Final loss / nats','最终损失 / nat'),('floor','Known entropy floor','已知熵下界'),('baseline','Constant 0.5 baseline','常数0.5基线'),('change','Swap source: maximum change','交换源：最大变化')],('The template already supplies the requested positions. No target self-attention or complete Transformer is trained.','模板已给出请求位置；没有训练目标自注意力或完整Transformer。')),
'bert':(('Selection is not corruption','选择不等于破坏'),('Twenty toy positions; the endpoints are ineligible. Bernoulli selection does not force exactly 15% in this sample.','二十个人工位置，首尾不可选；伯努利选择不保证该样本恰有15%入选。'),[('bar','outcomes','Count observed outcomes','数实际结果'),('bar','rates','Keep the denominator','保留分母'),('matrix','nsp','Topic matching is ambiguous','同主题仍有歧义')],[('selected','Actually selected positions','实际选中位置数'),('nsp_accuracy','Two-topic Bayes accuracy','两主题Bayes准确率'),('nsp_loss','Two-topic minimum loss','两主题最小损失')],('The NSP table is a separate exact synthetic calculation, not BERT performance. Random negatives can share a topic.','NSP表是独立人工精确计算，不是BERT性能；随机负例可以同主题。')),
'gpt':(('Weights or context','权重还是上下文'),('Two separate teaching mechanisms: scalar gradient updates and fixed Bayesian rules. Their performance is not directly compared.','两个独立教学机制：标量梯度更新与固定Bayes规则；不直接比较它们的性能。'),[('plot','weights','One parameter changes sign','一个参数改变符号'),('plot','context','Update the posterior','固定规则集合更新后验')],[('before','Inversion loss before adaptation','适配前取反损失'),('after','Inversion loss after adaptation','适配后取反损失'),('posterior','Inversion-rule posterior / two examples','两示例后的取反规则后验')],('The second example is not an implementation or inferred internal mechanism of GPT. Each curve uses its own stated unit.','第二个例子不是GPT实现或推定内部机制；曲线各用明确单位。')),
 't5':(('Mark where the pieces belong','标清片段应放哪里'),('Eight original tokens and two supplied missing spans. Sentinels identify gaps; counts exclude EOS and padding.','八个原词元、两段指定缺口；哨兵对应缺口，计数不含EOS和填充。'),[('tokens','original','Original tokens','原词元'),('tokens','source','Encoder source','编码器源'),('tokens','target','Decoder target','解码器目标'),('bar','lengths','Count both sides','数清两边长度')],[('source500','500 tokens / 75 missing / 25 spans: source','500词元 / 缺75 / 25段：源长'),('target500','Same example: target length','同一例子：目标长'),('total500','Same example: combined length','同一例子：总长')],('The inverse recovers every original token. These are prescribed spans, not the T5 random-span sampler or training results.','逆变换恢复全部原词元；这是指定片段，不是T5随机片段采样或训练结果。')),
'pretraining-objectives':(('Evidence sets the floor','证据改变损失下界'),('Three bits: C equals A XOR B with 10% independent noise. Every plotted value is an exact conditional entropy.','三个bit：C为A异或B，再加10%独立噪声；图中都是精确条件熵。'),[('bar','ar','Read from left to right','从左到右读取'),('bar','single','Hide only one bit','只隐藏一个bit'),('bar','pair','Hide B and C together','同时隐藏B和C')],[('ar_average','Autoregressive mean / nats per bit','自回归平均 / 每bit的nat'),('joint_per_bit','Joint missing pair / nats per bit','联合缺失二元组 / 每bit的nat'),('gap','Lost conditional dependence / nats','丢失的条件依赖 / nat')],('Different evidence and target units explain different losses; these bars do not rank BERT, GPT or T5.','损失不同来自证据和目标单位不同；这些柱条不为BERT、GPT或T5排名。')),
'next-token-prediction':(('A boundary changes the task','边界改变任务'),('Held-out content lengths 1 and 3 become 2 and 4 targets with EOS. A smoothed bigram table supplies all probabilities.','测试内容长度1和3，加EOS后为2和4个目标；概率全部来自平滑二元表。'),[('matrix','mask','Packed but independent','打包但保持独立'),('bar','averages','Which average is reported','报告哪种平均'),('plot','mass','Include completed sequences','计入已经结束的序列')],[('edges','Cross-document edges removed','去掉的跨文档边'),('targets','Predicted targets including EOS','包含EOS的预测目标数'),('ppl','Token perplexity','词元困惑度')],('Removed edges are not observed prediction errors. The mass curve includes immediate EOS; the remainder lies in longer sequences.','去掉的边不是观测预测错误；质量曲线含即时EOS，余量属于更长序列。')),
'masked-language-modeling':(('A score is not the same joint','分数不是原联合分布'),('Four artificial two-piece words. Exact compatible conditionals still produce an unnormalized overlapping product.','四个人工双词片词；即使条件相容，重叠条件乘积也未归一。'),[('matrix','joint','Original joint probability','原联合概率'),('matrix','normalized','Normalized exponential PLL','expPLL重新归一化'),('bar','ppl','Change the unit or visible pieces','改变单位或可见词片')],[('mass','Sum of exponential PLL','expPLL总和'),('before','Base winner index / 00,01,10,11','基础赢家编号 / 00、01、10、11'),('after','Reranked winner index / same list','重排赢家编号 / 同一列表')],('Normalization changes the table. Reranking selects an existing candidate; none of these numbers are measured BERT scores.','归一化改变了原表；重排只选已有候选，这些都不是BERT实测分数。'))}

def draw_tokens(c,key,tokens):
 x=20.;y=c.y+5;rowheight=36.;right=c.w-20
 for i,token in enumerate(tokens):
  width=max(34.,len(token)*8.+16)
  if x+width>right:x=20.;y+=rowheight
  assert x+width<=right
  color=TEAL if token.startswith('<extra_id_') else BLUE
  c.parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="28" rx="4" fill="{color}" fill-opacity="0.08" data-token-box="{key}:{i}"/>')
  c.text(x+width/2,y+18,token,'mono','middle',f'data-token="{key}:{i}"')
  x+=width+6
 c.y=y+rowheight+10

def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创有限计算，明确坐标、单位及可见信息；不是预训练模型基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original finite computations from the article program, with explicit axes, units and visible evidence; not pretrained-model benchmarks.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
  elif kind=='matrix':base.draw_matrix(c,key,d['grids'][key])
  else:draw_tokens(c,key,d['tokens'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
  out={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:out[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,text in out.items():
   if path.exists():
    if path.read_text()!=text:raise ValueError('Preserve prior output: '+str(path))
   else:
    with path.open('x') as f:f.write(text)
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
