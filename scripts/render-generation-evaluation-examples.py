"""Compute original012g figures only from the current paired article programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio
BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
PURPLE='#7c3aed'
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('video-generation','multimodal-alignment','generative-evaluation','synthetic-data-generation','generative-memorization','multihead-attention')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012g/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical paired program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},grids={},scope='Original finite synthetic computations; no natural-image/video/language benchmark or privacy guarantee.')
 r,p,b,n=d['result'],d['plots'],d['bars'],d['numbers']
 if topic=='video-generation':
  d['grids']['clips']=dict(values=r['clips'][:2],positions=5,frames=4)
  names=['independent','first','second'];labels=[bi('Independent frames','独立帧'),bi('First-order chain','一阶链'),bi('Second-order chain','二阶链')]
  b['coherence']=bars(labels,[r['models'][k]['coherent_mass'] for k in names],[0,1],bi('Probability of constant-direction clips','匀向片段的概率'),[ORANGE,BLUE,TEAL])
  b['nll']=bars(labels,[r['models'][k]['nll'] for k in names],[0,7],bi('Expected NLL / natural log per clip','期望NLL / 每片段自然对数'),[ORANGE,BLUE,TEAL])
  n['reversal']=r['reverse_tv']
 elif topic=='multimodal-alignment':
  d['grids']['coordinates']=dict(anchor=r['anchor'],observed=r['audio'],aligned=r['aligned'],domain=[-1.25,1.25])
  b['retrieval']=bars([bi('Before alignment','对齐前'),bi('Aligned anchors','锚点对齐后'),bi('Held-out angles','留出角度'),bi('Wrong pairing','错误配对')],[r[k] for k in ['before_accuracy','aligned_accuracy','heldout_accuracy','mispaired_accuracy']],[0,1],bi('Paired retrieval accuracy / same geometry','配对检索准确率 / 同一几何'),[ORANGE,TEAL,BLUE,ORANGE])
  b['unseen']=bars([bi('Identity mapping','恒等映射'),bi('Vertical reflection','垂直反射')],r['rank_deficient_unseen_accuracy'],[0,1],bi('Unseen vertical points / retrieval accuracy','未见垂直点 / 检索准确率'),[TEAL,ORANGE])
  n.update(identity_loss=r['rank_deficient_losses'][0],reflection_loss=r['rank_deficient_losses'][1],rotation_error=r['common_rotation_error'])
 elif topic=='generative-evaluation':
  d['grids']['prd']=dict(curves=[dict(key=k,label=bi(en,zh),color=color,precision=r['models'][k]['precision'],recall=r['models'][k]['recall']) for k,en,zh,color in [('correct','Correct','正确',TEAL),('drop','Drop one mode','丢一种模式',ORANGE),('noise','Add unrelated mass','混入无关质量',BLUE),('reweight','Same support, new weights','同支持改权',PURPLE)]],slopes=r['slopes'])
  labels=[];values=[];colors=[]
  for k,en,zh,col in [('drop','Drop','丢模式',ORANGE),('noise','Noise','混噪声',BLUE),('reweight','Reweight','改权',PURPLE)]:
   for metric,e,z in [('max_precision','max precision','最大精确率'),('max_recall','max recall','最大召回率')]:labels.append(bi(en+': '+e,zh+'：'+z));values.append(r['models'][k][metric]);colors.append(col)
  b['maxima']=bars(labels,values,[0,1],bi('Separate maxima need not occur together','两个最大值不一定同时取得'),colors)
  collision=r['moment_collision'];n.update(moment_distance=collision['gaussian_distance'],tv=collision['total_variation'],fourth_gap=collision['fourth_moment_gap'])
 elif topic=='synthetic-data-generation':
  names=['joint','independent','balanced','log_prior'];labels=[bi('Joint samples','联合样本'),bi('Independent samples','独立样本'),bi('Balanced samples','平衡样本'),bi('Log-prior samples','对数先验样本')]
  b['utility']=bars(labels+[bi('Independent population rule','独立总体规则')],[r['models'][k]['population_accuracy'] for k in names]+[r['independent_population_accuracy']],[0,1],bi('Target population accuracy / trained rule','目标总体准确率 / 所得规则'),[TEAL,ORANGE,BLUE,PURPLE,ORANGE])
  b['shift']=bars(labels,[r['models'][k]['total_variation'] for k in names],[0,.5],bi('Generator total variation from target','生成器相对目标的总变差'),[TEAL,ORANGE,BLUE,PURPLE])
  n.update(synthetic_rows=r['synthetic_rows'],heldout_rows=r['test_rows'],joint_test=r['models']['joint']['heldout_accuracy'],independent_test=r['models']['independent']['heldout_accuracy'],match_rate=r['models']['joint']['exact_training_row_fraction'])
 elif topic=='generative-memorization':
  rows=r['experiments'];x=[z['extra_copies'] for z in rows]
  p['exposure']=plot(x,[series('bits',[z['exposure_bits'] for z in rows],'Exposure','暴露度')],[0,256,0,6],bi('Additional artificial-canary copies','额外人工canary次数'),bi('Exposure / bits in 64-candidate space','暴露度 / 64候选空间中的比特'))
  p['probability']=plot(x,[series('mass',[z['canary_probability'] for z in rows],'Canary probability','canary概率',ORANGE)],[0,256,0,.12],bi('Additional copies / same five cases','额外次数 / 同五个设置'),bi('Probability per independent sample','每次独立采样概率'))
  n.update(rank63=rows[2]['rank'],rank64=rows[3]['rank'],prob64=rows[3]['canary_probability'],hit100=rows[3]['hit_in_100'],greedy=r['greedy_counterexample']['greedy_index'],mode=r['greedy_counterexample']['global_mode'])
 else:
  p['learning']=plot(range(0,1601,200),[series('loss',np.log10(r['training_half_mse']),'Student loss','学生损失')],[0,1600,-5,0],bi('Gradient updates / step size 0.5','梯度更新 / 步长0.5'),bi('log10(half MSE) / all output entries','log10(半MSE) / 全部输出条目'))
  b['heads']=bars([bi('Head 1: first token','头1：第一个token'),bi('Head 1: second token','头1：第二个token'),bi('Head 2: first token','头2：第一个token'),bi('Head 2: second token','头2：第二个token')],np.array(r['teacher_weights'])[:,0,:].ravel(),[0,1],bi('Teacher attention / query row 0','教师注意力 / 查询第0行'),[BLUE,BLUE,TEAL,TEAL])
  b['errors']=bars([bi('Mean-pool linear baseline','均值池化线性基线'),bi('Student training MSE','学生训练MSE'),bi('Student held-out MSE','学生留出MSE')],[r['mean_pool_readout_mse'],2*r['training_half_mse'][-1],r['heldout_mse']],[0,.5],bi('MSE / synthetic teacher targets','MSE / 合成教师目标'),[ORANGE,BLUE,TEAL])
  n.update(parameters=r['parameter_count'],permutation_error=r['head_permutation_error'])
 return audio.drawing.drawing.clean(d)

PANELS={
'video-generation':(('Motion needs memory','运动需要记忆'),('One dot, five ring cells, four frames. The first two training clips share a start and choose opposite fixed directions.','一个点、五格圆环、四帧。前两个训练片段起点相同，固定方向相反。'),[('clips','clips','One start, two futures','一个起点，两种未来'),('bar','coherence','Same frames, different motion','单帧相同，运动不同'),('bar','nll','Score the whole clip','为整个片段评分')],[('reversal','Balanced-direction reversal TV','平衡方向倒放的TV')],('Cells 0 and 4 are neighbors on the ring. These are count-fitted chains, not video diffusion or FVD. Reversal preserves the balanced target.','圆环上0与4相邻。这是计数拟合链，不是视频扩散或FVD。倒放保留平衡方向目标。')),
'multimodal-alignment':(('What anchors leave open','锚点可能留下歧义'),('Eight paired unit-circle points. Only orthogonal coordinate changes are fitted; audio and text here are synthetic numeric vectors.','八个配对单位圆点。只拟合正交坐标变换，音频/文字侧均为合成数值向量。'),[('scatter','coordinates','Before the coordinate fit','坐标拟合之前'),('bar','retrieval','Check the supplied pairing','检查给定配对'),('bar','unseen','An unseen direction','水平锚点遗漏一个方向')],[('identity_loss','Horizontal fit: identity MSE','水平拟合：恒等MSE'),('reflection_loss','Horizontal fit: reflection MSE','水平拟合：反射MSE'),('rotation_error','Common rotation: max score change','共同旋转：最大分数变化')],('Both horizontal-anchor fits have zero loss. Identity and vertical reflection disagree on unseen vertical points. This is not ImageBind training.','水平锚点上的两种拟合损失都为零，恒等与垂直反射却在未见垂直点上不同；不是ImageBind训练。')),
'generative-evaluation':(('Metrics have blind spots','指标也会遗漏区别'),('Exact four-state PRD curves at five supplied slopes. Curves describe fixed distributions, not classifier thresholds.','在五个给定斜率上计算四状态PRD。曲线描述固定分布，不是分类阈值。'),[('prd','prd','Shared probability mass','共同概率质量'),('bar','maxima','Maxima can occur separately','最大值可以分别取得')],[('moment_distance','Moment collision: Gaussian distance','矩碰撞：Gaussian距离'),('tv','Moment collision: total variation','矩碰撞：总变差'),('fourth_gap','Moment collision: fourth-moment gap','矩碰撞：四阶矩差')],('The collision uses mean 0 and variance 1 for both distributions, yet disjoint supports. It is a supplied-feature calculation, not image FID.','反例两分布均值0、方差1，支持却不相交。它是给定特征计算，不是图像FID。')),
'synthetic-data-generation':(('More rows, less structure','行数更多，关系可能丢失'),('Four generators each supply 4096 rows; a separate target test has 10000 rows. Every table and label is artificial.','四种生成器各提供4096行，独立目标测试有10000行。表格与标签全为人工构造。'),[('bar','utility','Utility of the fitted classifier','所得分类器的用途'),('bar','shift','Same utility, changed data','有用不代表分布相同')],[('synthetic_rows','Generated training rows / each','每组生成训练行数'),('heldout_rows','Independent target test rows','独立目标测试行数'),('joint_test','Joint samples: held-out accuracy','联合样本：留出准确率'),('independent_test','Independent samples: held-out accuracy','独立样本：留出准确率'),('match_rate','Joint model: exact training-row matches','联合模型：精确训练行匹配率')],('Finite independent samples happen to score 0.74; the exact independent-population rule scores 0.5. All eight possible rows occur in training, so matches alone do not prove memorization.','有限独立样本恰得.74，精确独立总体规则仅.5。八种可能行都在训练中，匹配本身不证明记忆。')),
'generative-memorization':(('First is not certain','第一名不等于概率一'),('64 artificial equal-length candidates. Add copies of the initially rarest symbol and keep the candidate space fixed.','64个人工等长候选。给原本最少见的符号增加次数，候选空间保持不变。'),[('plot','exposure','Ranking saturates first','排名先饱和'),('plot','probability','Sampling uses probability mass','采样使用概率质量')],[('rank63','63 extra copies: inclusive rank','额外63次：含平局排名'),('rank64','64 extra copies: inclusive rank','额外64次：含平局排名'),('prob64','64 extra copies: one-shot probability','额外64次：单次采样概率'),('hit100','64 extra copies: hit in 100 draws','额外64次：100次抽样命中率'),('greedy','Separate four-sequence case: greedy ID','独立四序列例：贪心ID'),('mode','Separate four-sequence case: global mode','独立四序列例：全局最高概率ID')],('Lines connect the five evaluated copy counts. Ties count inclusively. Exposure is defined for this candidate space; no neural attack or privacy guarantee is claimed.','线连接五个实际计算的重复次数。同分项计入排名。暴露度相对于这个候选空间，无神经攻击或隐私保证。')),
'multihead-attention':(('Read separately, then combine','分别读取，再组合'),('Two heads, width 4, 64 trained weights. The fixed teacher prefers opposite tokens; all student projections are learned.','两个头、宽度4、64个训练权重。固定教师偏好相反token，学生全部投影都参与学习。'),[('bar','heads','Separate teacher readings','教师各头分别读取'),('plot','learning','Fit the declared teacher','拟合已声明的教师'),('bar','errors','An averaging bottleneck','一个受限平均基线')],[('parameters','Learned scalar weights','学习的标量权重'),('permutation_error','Head permutation: max output change','头置换：最大输出变化')],('The mean-pool baseline loses a difference on this task. It is not a theorem against every single-head network. The student fits synthetic targets, not language.','均值池化基线在本任务丢失差异，不是所有单头网络必劣的定理。学生拟合合成目标，不是语言。'))}

def draw_clips(c,record):
 cell=12;size=5*cell;gap=(c.w-40-4*size)/3
 for k,row in enumerate(record['values']):
  c.para(c.choose('Counterclockwise' if k==0 else 'Clockwise','逆时针' if k==0 else '顺时针'))
  y=c.y
  for t,position in enumerate(row):
   left=20+t*(size+gap);c.text(left,y,f't={t+1}','small')
   for j in range(5):
    v=int(j==position);c.parts.append(f'<rect x="{left+j*cell}" y="{y+10}" width="{cell}" height="18" fill="{BLUE if v else "#ffffff"}" stroke="#b8c9df" stroke-width="0.6" data-clip="{k}" data-frame="{t}" data-cell="{j}" data-value="{v}"/>')
   c.text(left,y+47,f'x={position}','small')
  c.y=y+74
 c.para(c.choose('Each frame lists cells 0..4 from left to right; the ends connect.','每帧从左到右为0到4格，首尾相连。'))

def draw_scatter(c,record):
 size=min(260,c.w-100);left=(c.w-size)/2;top=c.y+12;lo,hi=record['domain'];scale=size/(hi-lo)
 def xy(v):return left+(v[0]-lo)*scale,top+size-(v[1]-lo)*scale
 zero=xy([0,0]);c.line(left,zero[1],left+size,zero[1]);c.line(zero[0],top,zero[0],top+size)
 for value in [-1,1]:
  x,y=xy([value,0]);c.text(x,zero[1]+17,str(value),'small','middle');x,y=xy([0,value]);c.text(zero[0]-8,y,str(value),'small','end')
 for i,(anchor,observed) in enumerate(zip(record['anchor'],record['observed'])):
  x1,y1=xy(anchor);x2,y2=xy(observed);c.parts.append(f'<line x1="{x1:.8f}" y1="{y1:.8f}" x2="{x2:.8f}" y2="{y2:.8f}" stroke="#a5b4cc" stroke-width="1.2" data-correspondence="{i}"/>')
 for key,color in [('anchor',BLUE),('observed',ORANGE)]:
  for i,value in enumerate(record[key]):
   x,y=xy(value);radius=6 if key=='anchor' else 3;fill='#ffffff' if key=='anchor' else color;c.parts.append(f'<circle cx="{x:.8f}" cy="{y:.8f}" r="{radius}" fill="{fill}" stroke="{color}" stroke-width="1.5" data-scatter="{key}" data-index="{i}" data-left="{left}" data-top="{top}" data-size="{size}"/>')
 c.y=top+size+20;c.para(c.choose('Equal x/y scales. Blue rings: anchors; orange dots: audio. Lines join paired rows; nearby unpaired points are wrong matches.','x/y等比例。蓝环：锚点；橙点：音频。线连接配对行；靠近的非配对点是错误匹配。'))

def draw_prd(c,record):
 size=min(260,c.w-100);left=(c.w-size)/2;top=c.y+12;c.line(left,top,left,top+size);c.line(left,top+size,left+size,top+size)
 for value in [0,1]:c.text(left+value*size,top+size+18,str(value),'small','middle');c.text(left-10,top+(1-value)*size,str(value),'small','end')
 for curve in record['curves']:
  points=[(left+x*size,top+(1-y)*size) for x,y in zip(curve['recall'],curve['precision'])];coords=' '.join(f'{x:.8f},{y:.8f}' for x,y in points)
  c.parts.append(f'<polyline points="{coords}" fill="none" stroke="{curve["color"]}" stroke-width="2" data-prd="{curve["key"]}" data-left="{left}" data-top="{top}" data-size="{size}"/>')
  for i,(x,y) in enumerate(points):c.parts.append(f'<circle cx="{x:.8f}" cy="{y:.8f}" r="3" fill="{curve["color"]}" data-prd-point="{curve["key"]}" data-index="{i}"/>')
 c.y=top+size+34;c.para(c.choose('Horizontal: recall. Vertical: precision.','横轴：召回率。纵轴：精确率。'))
 for curve in record['curves']:
  c.parts.append(f'<rect x="20" y="{c.y+5}" width="12" height="5" fill="{curve["color"]}"/>');c.text(40,c.y+13,curve['label']['zh' if c.zh else 'en'],'small');c.y+=24
 c.y+=10

def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创有限计算，坐标与假设明确；非真实图像或语言模型基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original finite computations from the article program, with explicit axes and assumptions; not natural-image or language benchmarks.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
  elif kind=='clips':draw_clips(c,d['grids'][key])
  elif kind=='scatter':draw_scatter(c,d['grids'][key])
  else:draw_prd(c,d['grids'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');a=parser.parse_args()
 for t in TOPICS:
  d=compute(t,a.production);folder=R/'public/examples/generative'/t;folder.mkdir(parents=True,exist_ok=True)
  outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ('en','zh'):
   for mobile in (False,True):outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(t,d,lang=='zh',mobile)
  for path,value in outputs.items():
   if path.exists():
    if path.read_text()!=value:raise ValueError(f'Preserve prior output before replacement: {path}')
   else:
    with path.open('x') as out:out.write(value)
  print(t+': four computed SVG variants')
if __name__=='__main__':main()
