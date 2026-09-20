"""Compute012h figures exclusively from identical current bilingual MDX programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio;BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('causal-masking','positional-encoding','rotary-embeddings','relative-position','encoder-only-models','decoder-only-models')
def matrix(values,rows,columns,maximum,xlabel,ylabel):return dict(values=values,rows=rows,columns=columns,maximum=maximum,xlabel=xlabel,ylabel=ylabel)
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012h/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical paired program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original synthetic calculations from actual MDX; no BERT/GPT training or language benchmark.')
 r,n,p,b,g=d['result'],d['numbers'],d['plots'],d['bars'],d['grids']
 if topic=='causal-masking':
  for key,src in [('correct','allowed_rectangular'),('wrong','wrong_local_triangle')]:g[key]=matrix(r[src],[3,4],list(range(5)),1,bi('Columns: key positions 0..4','列：key位置0至4'),bi('Rows: absolute query positions','行：query绝对位置'))
  b['future']=bars([bi('Causal stack','因果堆栈'),bi('Unrestricted stack','不受限堆栈')],[r['causal_prefix_change'],r['unmasked_prefix_change']],[0,2],bi('Maximum prefix change / future perturbed','改动未来后的前缀最大变化'),[TEAL,ORANGE])
  n.update(cache=r['cached_chunk_error'],unshifted=r['unshifted_copy_accuracy'],shifted=r['shifted_copy_accuracy'])
 elif topic=='positional-encoding':
  x=r['future_positions'];p['extrapolate']=plot(x,[series('target',x,'Target position','目标位置',TEAL),series('prediction',r['future_predictions'],'Fitted readout','拟合读出')],[4,11,0,12],bi('Unseen positions / fit used 0..3','未见位置 / 拟合只用0至3'),bi('Predicted position / scalar readout','预测位置 / 标量读出'))
  b['permutation']=bars([bi('Without positions','不加位置向量'),bi('Fixed position slots','固定位置槽位')],[r['no_position_permutation_error'],r['fixed_position_permutation_gap']],[0,2],bi('Permutation comparison / max output gap','置换比较 / 输出最大差异'),[TEAL,ORANGE])
  n.update(norm=r['position_norms'][0],train_mse=r['train_mse'],future_mse=r['future_mse'],shift_error=r['sinusoid_shift_error'],pure_dot=r['pure_position_dot_shift_error'],content_dot=r['additive_content_dot_shift_gap'])
 elif topic=='rotary-embeddings':
  positions=[0,3,6];g['rotation']=dict(positions=positions,vectors=m.rotate(np.tile([1.,0.],(3,1)),positions).tolist(),domain=[-1.25,1.25])
  p['cosine']=plot(r['distances'],[series('raw',r['single_pair_scores'],'Raw inner product','原始内积')],[0,16,-1,1],bi('Integer distance / frequency 1','整数距离 / 频率为1'),bi('Raw dot product / before sqrt(2) scaling','原始内积 / 尚未除以根号二'))
  b['positions']=bars([bi('Common offset +40','共同偏移+40'),bi('Double positions','位置加倍'),bi('Reset query origin','重置query原点')],[r['common_offset_error'],r['doubled_positions_gap'],r['wrongly_reset_query_gap']],[0,1.5],bi('Maximum scaled-score difference','缩放分数最大差异'),[TEAL,ORANGE,ORANGE])
  n.update(norm_error=r['norm_error'],relative_error=r['relative_identity_error'],cache=r['cached_offset_error'])
 elif topic=='relative-position':
  g['offsets']=matrix((np.array(r['relative_index_grid'])-2).tolist(),list(range(5)),list(range(5)),2,bi('Columns: key positions 0..4','列：key位置0至4'),bi('Rows: query; cells: clipped key minus query','行：query；格内：截断后的key减query'))
  p['clipping']=plot(r['clipped_offsets'],[series('score',r['clipped_logits'],'Equal content keys','相同内容key')],[0,50,-1,0],bi('Supplied positive offsets / clipped at 2','给定正偏移 / 在2处截断'),bi('Scaled logit / fixed query and equal keys','缩放logit / query固定且key相同'))
  b['queries']=bars([bi('Query [1,0]','Query [1,0]'),bi('Query [-1,0]','Query [-1,0]')],r['opposite_query_relative_logits'],[-2,2],bi('Same relative key / positional contribution','同一相对key / 位置贡献'),[BLUE,ORANGE])
  n.update(translation=r['translation_error'],output_gap=r['value_terms_output_gap'],weight_gap=r['value_terms_weight_error'])
 elif topic=='encoder-only-models':
  models=r['models'];g['visibility']=matrix([models[k]['weights'] for k in ['bidirectional','left_only']],[bi('Bi','双向'),bi('Left','左侧')],[bi('Left','左侧'),bi('MASK','MASK'),bi('Right','右侧')],1,bi('Columns: input token positions','列：输入token位置'),bi('Rows: visibility; cells: attention probability','行：可见性；格内：注意力概率'))
  curves=[models[k]['curve'] for k in ['bidirectional','left_only']];xs=[a[0] for a in curves[0]]
  p['training']=plot(xs,[series('bi',[a[1] for a in curves[0]],'Bidirectional','双向'),series('left',[a[1] for a in curves[1]],'Left-only','仅左侧',ORANGE)],[0,400,0,.75],bi('Readout update / 2 trained parameters','读出更新步 / 只训练2参数'),bi('Expected binary cross-entropy / natural log','期望二元交叉熵 / 自然对数'))
  b['mass']=bars([bi('Original joint','原联合分布'),bi('Conditional product','条件概率乘积')],[r['joint_mass'],r['product_of_conditionals_mass']],[0,2],bi('Total mass / separate two-bit example','总质量 / 独立二元例子'),[TEAL,ORANGE])
  n.update(bi_loss=models['bidirectional']['loss'],left_loss=models['left_only']['loss'],entropy=r['conditional_entropy'],excess=models['bidirectional']['loss']-r['conditional_entropy'])
 else:
  xs=[x[0] for x in r['curve']];excess=[x[1]-r['optimal_conditional_loss'] for x in r['curve']];assert min(excess)>0
  p['training']=plot(xs,[series('excess',np.log10(excess),'Log10 loss gap','损失差的log10')],[0,600,-6,0],bi('Gradient update / all 19 parameters','梯度更新步 / 全部19参数'),bi('Log10 loss above the known optimum','超出已知最优损失的差值之log10'))
  labels=['00','01','10','11'];g['joint']=matrix(np.array(r['joint_probabilities']).reshape(4,4).tolist(),labels,labels,.3,bi('Columns: last two bits','列：后两个bit'),bi('Rows: first two bits; cells: learned probability','行：前两个bit；格内：所学概率'))
  n.update(loss=r['conditional_loss'],floor=r['optimal_conditional_loss'],prob_error=r['maximum_conditional_probability_error'],mass=r['joint_mass'],cache=r['cached_error'],scalars=r['cache_scalars'],parameters=r['parameters'])
 return audio.drawing.drawing.clean(d)

PANELS={
'causal-masking':(('Read the right history','读取正确的历史'),('Three cached tokens, then two queries. Blue means allowed; white means blocked. The row labels are absolute positions.','先缓存三个token，再输入两个query。蓝色可读，白色屏蔽；行标签是绝对位置。'),[('matrix','correct','Correct cache mask','正确缓存掩码'),('matrix','wrong','Wrong local triangle','错误的局部下三角'),('bar','future','Change only the future','只改动未来')],[('cache','Cached chunk: output error','缓存块：输出误差'),('unshifted','Unshifted copying: accuracy','未移位复制：准确率'),('shifted','Shifted copying: accuracy','移位后复制：准确率')],('Copy accuracy uses one alternating sequence and a fixed copying rule. It is not trained-model accuracy.','复制准确率只针对一段交替序列和固定复制规则，不是训练模型成绩。')),
'positional-encoding':(('A coordinate is not a skill','有坐标不等于学会了'),('Eight fixed sinusoidal coordinates. A minimum-norm readout fits four positions; the next eight positions test extrapolation.','八维固定正弦坐标。最小范数读出拟合四个位置，再用后八个位置检验外推。'),[('plot','extrapolate','Where the readout misses','读出在哪里偏离'),('bar','permutation','Move tokens or whole rows','移动token还是完整行')],[('norm','Position-vector norm','位置向量范数'),('train_mse','Training position MSE','训练位置MSE'),('future_mse','New position MSE','新位置MSE'),('shift_error','Sinusoidal shift error','正弦平移误差'),('pure_dot','Pure position: dot shift gap','纯位置：内积平移差异'),('content_dot','With content: dot shift gap','加入内容：内积平移差异')],('This is a scalar position target, not a language task. Tiny errors stay visible in scientific notation.','这是标量位置目标，不是语言任务。极小误差用科学计数保留。')),
'rotary-embeddings':(('Rotation can return','旋转可以再次靠近'),('One active coordinate pair exposes the geometry. The other test uses width 8 and fixed random content vectors.','一个活跃坐标对展示几何；另一项测试使用八维固定随机内容向量。'),[('rotation','rotation','Three unit vectors','三根单位向量'),('plot','cosine','Distance need not lower a score','距离增加，分数未必下降'),('bar','positions','Keep the position convention','保持位置约定')],[('norm_error','Rotation norm error','旋转范数误差'),('relative_error','Relative identity error','相对恒等式误差'),('cache','Correct cache: score error','正确缓存：分数误差')],('The raw cosine curve is not a monotonic decay theorem. Cached rotated keys need consistent query positions.','原始余弦曲线不是单调衰减定理。缓存的旋转key需要一致的query位置。')),
'relative-position':(('Offsets carry direction','偏移带有方向'),('Radius 2 clips key-minus-query offsets. Blue is positive, orange is negative; zero cells are white.','半径2截断key减query的偏移。蓝色为正，橙色为负，白格为零。'),[('matrix','offsets','A signed relation table','有方向的关系表'),('plot','clipping','Far offsets share an entry','远偏移共享表项'),('bar','queries','The query still matters','query仍然重要')],[('translation','Common shift: output error','共同平移：输出误差'),('output_gap','Change relative values: output','改相对value：输出差异'),('weight_gap','Change relative values: weights','改相对value：权重差异')],('Lines join four supplied offsets. Content keys are equal only in that example; this is not a T5 bucket implementation.','连线连接四个给定偏移；只在该例中使用相同内容key。这里没有实现T5分桶。')),
'encoder-only-models':(('See the missing evidence','读取缺失的证据'),('Four synthetic contexts. The right bit sets the soft target; attention is fixed and only the readout is trained.','四个人工上下文，右bit决定软目标。注意力固定，只训练读出。'),[('matrix','visibility','A mask token can be read','mask token也能被读取'),('plot','training','What the visible input allows','可见输入提供什么'),('bar','mass','A product is not always a joint','乘积未必是联合分布')],[('bi_loss','Bidirectional: final loss','双向：最终损失'),('left_loss','Left-only: final loss','仅左侧：最终损失'),('entropy','Known conditional entropy','已知条件熵'),('excess','Bidirectional loss above entropy','双向损失超出条件熵')],('The middle MASK has positive attention weight. The mass example is separate; these are not language benchmark results.','中间MASK有正注意力权重。总质量使用独立例子；这些不是语言基准成绩。')),
'decoder-only-models':(('Normalize, then check fit','先核归一，再看拟合'),('One causal head, width 2, all 19 weights trained. Sixteen binary strings have length four; this is a small synthetic decoder.','一个因果头、宽度2，训练全部19参数。十六个二元串长度均为四，是小型合成解码器。'),[('plot','training','A small error still remains','仍然存在小误差'),('matrix','joint','All sixteen sequence probabilities','十六个序列的概率')],[('loss','Final conditional loss','最终条件损失'),('floor','Known optimum','已知最优值'),('prob_error','Largest conditional-probability error','最大条件概率误差'),('mass','Sequence probability sum','序列概率之和'),('cache','Chunked cache: logit error','分块缓存：logit误差'),('scalars','Stored cache scalars / batch 16','缓存标量数 / 批次16'),('parameters','Trained parameters','训练参数数')],('Normalized does not mean exactly fitted. The task already has a simple Markov solution; no language generalization is claimed.','归一化不等于精确拟合。本任务已有简单马尔可夫解，没有语言泛化结论。'))}

def draw_matrix(c,key,record):
 lang='zh' if c.zh else 'en';a=np.asarray(record['values']);rows,cols=a.shape;left=64.;top=c.y+28;total=c.w-90.;cw=total/cols;ch=40.;maximum=record['maximum'];assert maximum>0 and np.max(np.abs(a))<=maximum
 c.para(record['ylabel'][lang]);top=c.y+25
 def label(value):return value[lang] if isinstance(value,dict) else str(value)
 for j,x in enumerate(record['columns']):c.text(left+(j+.5)*cw,top-10,label(x),'small','middle')
 for i,row in enumerate(a):
  c.text(left-8,top+i*ch+25,label(record['rows'][i]),'small','end')
  for j,value in enumerate(row):
   color='#ffffff' if value==0 else (ORANGE if value<0 else BLUE);opacity=1 if value==0 else abs(value)/maximum
   c.parts.append(f'<rect x="{left+j*cw:.8f}" y="{top+i*ch:.8f}" width="{cw:.8f}" height="{ch:.8f}" fill="{color}" fill-opacity="{opacity:.12f}" stroke="#cbd5e1" stroke-width="0.8" data-matrix="{key}" data-row="{i}" data-column="{j}" data-value="{value}" data-left="{left}" data-top="{top}" data-total-width="{total}"/>')
   c.text(left+(j+.5)*cw,top+i*ch+25,f'{value:.3g}','mono','middle',f'data-matrix-label="{key}:{i}:{j}" style="fill:{"white" if value!=0 and opacity>.6 else "#172b4d"}"')
 c.y=top+rows*ch+24;c.para(record['xlabel'][lang]);c.para(c.choose('Color magnitude scale: 0 to ','颜色绝对值刻度：0至')+f'{maximum:g}')

def draw_rotation(c,record):
 size=220.;left=(c.w-size)/2;top=c.y+12;lo,hi=record['domain'];scale=size/(hi-lo)
 def xy(v):return left+(v[0]-lo)*scale,top+size-(v[1]-lo)*scale
 ox,oy=xy([0,0]);c.line(left,oy,left+size,oy);c.line(ox,top,ox,top+size)
 c.parts.append(f'<circle cx="{ox}" cy="{oy}" r="{scale}" fill="none" stroke="#cbd5e1" stroke-width="1"/>')
 for tick in [-1,1]:
  x,y=xy([tick,0]);c.text(x,oy+18,str(tick),'small','middle');x,y=xy([0,tick]);c.text(ox-9,y+4,str(tick),'small','end')
 for i,(position,vector,color) in enumerate(zip(record['positions'],record['vectors'],[BLUE,ORANGE,TEAL])):
  x,y=xy(vector);c.parts.append(f'<line x1="{ox:.8f}" y1="{oy:.8f}" x2="{x:.8f}" y2="{y:.8f}" stroke="{color}" stroke-width="2" data-rotation="{i}" data-left="{left}" data-top="{top}" data-size="{size}"/>');c.parts.append(f'<circle cx="{x:.8f}" cy="{y:.8f}" r="3" fill="{color}"/>');c.text(x+7,y+(16 if position==6 else -6),f'p={position}','small')
 c.y=top+size+25;c.para(c.choose('Equal x/y scales. Positions 0, 3 and 6; first-pair frequency is 1.','x/y等比例；位置0、3、6，第一对频率为1。'))

def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创有限计算；坐标、单位和模型边界明确，不是语言基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original finite calculations from the article program; explicit axes, units and model scope, not language benchmarks.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
  elif kind=='matrix':draw_matrix(c,key,d['grids'][key])
  else:draw_rotation(c,d['grids'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--production',action='store_true');args=p.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True);out={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:out[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,text in out.items():
   if path.exists():
    if path.read_text()!=text:raise ValueError('Preserve prior output before replacement: '+str(path))
   else:
    with path.open('x') as f:f.write(text)
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
