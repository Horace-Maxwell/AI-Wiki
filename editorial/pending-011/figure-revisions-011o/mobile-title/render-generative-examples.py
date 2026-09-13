"""Computed 011o figures from actual bilingual MDX; snapshots never overwritten."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio;BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('generative-models','autoregressive-models')
def grid(values,enx,zhx,eny,zhy):
 a=np.asarray(values);return dict(values=a.tolist(),rows=list(range(a.shape[0])),columns=list(range(a.shape[1])),flip=False,signed=False,xlabel=bi(enx,zhx),ylabel=bi(eny,zhy))
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011o/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},grids={},bars={},scope='Exact invented binary distributions; no real-data generalization or neural media-generation benchmark.')
 r=d['result'];n=d['numbers'];p=d['plots'];g=d['grids'];b=d['bars']
 if topic==TOPICS[0]:
  keys=['truth','independent','latent_mixture','memorizer'];labels=[bi('True distribution','真实分布'),bi('Independent','独立模型'),bi('Latent mixture','潜变量混合'),bi('Memorizer','记忆器')]
  g['joint']=grid([r['models'][k] for k in keys],'State / 0=000 through 7=111','状态 / 0=000至7=111','Model row / 0 true, 1 independent, 2 mixture, 3 memorizer','模型行 / 0真实、1独立、2混合、3记忆器')
  b['valid']=bars(labels,[r['metrics'][k]['valid_mass'] for k in keys],[0,1],bi('Probability of all-equal bits','比特全相同的概率'),[BLUE,ORANGE,TEAL,ORANGE])
  b['nll']=bars(labels[:3],[r['metrics'][k]['nll'] for k in keys[:3]],[0,2.2],bi('Finite NLL / nats per vector','有限NLL / 每向量nat'),[BLUE,ORANGE,TEAL])
  d['undefined']={'memorizer_nll':dict(value=r['metrics']['memorizer']['nll'],support_failure=r['metrics']['memorizer']['support_failure'],reason='Positive target probability assigned zero model probability; infinite NLL, not zero.')}
  p['em']=plot(range(len(r['mixture']['history'])),[series('nll',r['mixture']['history'],'Constrained EM NLL','约束EM的NLL')],[0,40,.6,1.6],bi('EM update / initial then 40 steps','EM更新 / 初值及40步'),bi('Nats per vector','每向量nat'))
  d['dimension_cases']=[m.high_dimensional_mix(k) for k in (3,8,32,128)]
  p['dimension']=plot([v['dimension'] for v in d['dimension_cases']],[series('gap',[v['excess_nll_per_dimension'] for v in d['dimension_cases']],'Actual NLL gap','实际NLL差'),series('bound',[v['bound_per_dimension'] for v in d['dimension_cases']],'Upper bound','上界',ORANGE)],[3,128,0,1.6],bi('Bit dimension / selected values','比特维数 / 选取四个值'),bi('Extra NLL / nats per bit','额外NLL / 每比特nat'))
  n.update(independent_tv=r['metrics']['independent']['total_variation'],memorizer_tv=r['metrics']['memorizer']['total_variation'],valid128=r['high_dimensional']['valid_sample_mass'],gap128=r['high_dimensional']['excess_nll_per_dimension'])
 else:
  g['w']=grid(np.asarray(r['masks']['w'],int),'Hidden unit / degrees 1,2,3,1,2,3','隐藏单元 / 度数1、2、3、1、2、3','Input coordinate / natural order','输入坐标 / 自然顺序')
  g['v']=grid(np.asarray(r['masks']['v'],int),'Output coordinate / natural order','输出坐标 / 自然顺序','Hidden unit / same six units','隐藏单元 / 同一组六单元')
  g['a']=grid(np.asarray(r['masks']['a'],int),'Output coordinate / natural order','输出坐标 / 自然顺序','Direct input coordinate','直接输入坐标')
  p['loss']=plot(range(0,501,10),[series('nll',r['training']['history'],'Target-weighted NLL','目标加权NLL')],[0,500,1.5,2.9],bi('Training update / every tenth step','训练步 / 每10步取点'),bi('Nats per four-bit vector','每四比特向量nat'))
  p['joint']=plot(range(16),[series('target',r['target'],'Exact target','精确目标'),series('model',r['distribution'],'Trained joint','训练联合',TEAL),series('sample',r['sampled'],'4000 draws','4000次抽样',ORANGE)],[0,15,0,.4],bi('State / 0=0000 through 15=1111','状态 / 0=0000至15=1111'),bi('Probability or empirical frequency','概率或经验频率'))
  p['order']=plot(range(16),[series('natural',r['distribution'],'Trained order','训练顺序'),series('reverse',r['reversed_distribution'],'Reverse / same weights','反序 / 同权重',ORANGE)],[0,15,0,.4],bi('State / binary lexicographic index','状态 / 二进制字典序编号'),bi('Joint probability','联合概率'))
  b['mass']=bars([bi('Valid autoregressive','合法自回归'),bi('Copying scores','复制分数')],[r['total'],r['leaky']['total']],[0,16],bi('Sum across all 16 strings','全部16串上的总和'),[BLUE,ORANGE])
  n.update(stored=r['parameter_count'],effective=sum(r['active_weights'].values())+10,masked=r['parameter_count']-sum(r['active_weights'].values())-10,first=r['training']['first'],last=r['training']['last'],causal=r['causal_error'],copy_loss=r['leaky']['per_row_reconstruction_nll'],reversed_total=r['reversed_total'])
 return audio.drawing.drawing.clean(d)
def render(topic,d,zh,mobile):
 titles={TOPICS[0]:('Good samples, missing mass','样本合格，分布缺失'),TOPICS[1]:('Do the probabilities sum to one?','概率之和真的是1吗？')}
 c=audio.AudioFigure(360 if mobile else 640,titles[topic][zh],zh)
 def para(en,cn):c.para(c.choose(en,cn))
 def chart(k):c.chart(k,d['plots'][k])
 def matrix(k):c.grid(k,d['grids'][k])
 def bar(k):shared.draw_bars(c,k,d['bars'][k])
 def num(k,en,cn):c.number(d,k,en,cn)
 if topic==TOPICS[0]:
  para('Invented device: 000 or 111 with equal probability. Inspect the entire eight-state space.','虚构设备等概率输出000或111。观察完整八状态空间。')
  c.heading('Same marginals, different joint','边缘相同，联合不同');matrix('joint')
  para('Rows: true, independent, mixture, memorizer. Darker blue means more probability; all rows use the same scale.','各行依次为真实、独立、混合、记忆器。蓝色越深概率越大，四行使用相同标尺。')
  c.heading('Separate validity and likelihood','有效性与似然分别看');bar('valid');bar('nll')
  para('Memorizer NLL: +infinity. It assigns zero probability to 111. No finite bar is drawn; the missing bar is not a zero score.','记忆器NLL：正无穷。它给111零概率；不画有限条形，缺少条形不表示零分。')
  num('independent_tv','Independent TV','独立模型总变差');num('memorizer_tv','Memorizer TV','记忆器总变差')
  c.heading('Constrained mixture fitting','约束混合拟合');chart('em')
  para('Two equal-weight components; bit bounds [0.05,0.95]. The first update reaches the constrained solution. Repeating it is not further improvement.','两个等权成分，比特参数限制[.05,.95]；第一步已达约束解，此后重复不算进一步改善。')
  c.heading('A per-bit score can hide noise','逐比特分数会掩盖噪声');chart('dimension');num('valid128','Valid probability / 128 bits','有效概率 / 128比特');num('gap128','Extra NLL / per bit','额外NLL / 每比特')
  para('Mixture: 1% true two-endpoint distribution, 99% uniform noise. Lines connect selected dimensions; validity is an invented all-equal rule, not visual quality.','混合：1%真实双端点分布、99%均匀噪声。连线连接选取的维数；有效性是人为的全相同规则，不是视觉质量。')
 else:
  para('Four-bit target: first bit fair, each next bit copies its predecessor with probability 0.9.','四比特目标：首位公平，后续每位以.9概率复制前位。')
  c.heading('Keep only earlier-input paths','只保留更早输入路径');matrix('w');matrix('v');matrix('a')
  para('Blue cells are allowed weights, white cells are masked. Rows are sources and columns are destinations; the output mask uses a strict degree comparison.','蓝格允许权重，白格被掩。行是起点、列是终点；输出掩码使用严格度数比较。')
  num('stored','Stored array parameters','数组存储参数');num('effective','Effective parameters','有效参数');num('masked','Masked zero derivatives','被掩零导数');num('causal','Future flip / prefix error','翻转未来 / 前缀误差')
  c.heading('Fit a known distribution','拟合已知分布');chart('loss');num('first','Initial NLL','初始NLL');num('last','Final NLL','最终NLL');chart('joint')
  para('All 16 states use exact target weights; no held-out data. The sample curve uses seed 7 and fluctuates around the exact model. Lines join discrete state IDs.','全部16状态用精确目标权重，没有留出数据。抽样曲线用种子7，在精确模型附近波动；线连接离散状态编号。')
  c.heading('A copied answer is not a joint','复制答案不是联合概率');bar('mass');num('copy_loss','Copying NLL / per vector','复制NLL / 每向量')
  para('Self-reading logits use kappa=4. The reconstruction score is low, but the proposed mass exceeds 14; normalization fails.','自看输入的logit取kappa=4。重建分数低，伪概率总和却超过14，归一化失败。')
  c.heading('Order changes the model','顺序会改变模型');chart('order');num('reversed_total','Reversed-order total mass','反序总质量')
  para('Reverse the masks but reuse the trained weights. Both joints normalize, yet individual probabilities change. No retraining or order-agnostic result is claimed.','反转掩码顺序但复用训练权重。两个联合都归一化，单项概率却改变；没有重训或宣称顺序无关。')
 para('Computed from the complete article program; see assumptions and exercises in the text.','从正文完整程序实际计算；假设和习题见文章。');return c.finish()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  computed=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
  if path.exists():
   d=json.loads(path.read_text())
   if not audio.drawing.drawing.equivalent(computed,d):raise ValueError('Preserve previous numeric snapshot')
  else:
   d=computed
   with path.open('x') as f:json.dump(d,f,indent=2,ensure_ascii=False,allow_nan=False);f.write('\n')
  for l in ('en','zh'):
   for mobile in (False,True):(folder/(l+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,l=='zh',mobile))
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
