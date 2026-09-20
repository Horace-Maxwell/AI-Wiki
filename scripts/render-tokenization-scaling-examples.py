"""Compute 012j figures from the actual paired manuscripts; preserve existing assets."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, re, types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pretraining_figures',R/'scripts/render-pretraining-examples.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('tokenizer-bpe','sentencepiece','tokenizer-unigram','scaling-laws')


def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-012/drafts-012j/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical paired program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},plots={},bars={},tokens={},scope='Computed teaching corpus or synthetic loss; SentencePiece uses the real pinned 0.2.1 library. No language benchmark reproduction.')
 r,n,p,b,t=d['result'],d['numbers'],d['plots'],d['bars'],d['tokens']
 if topic=='tokenizer-bpe':
  lengths=[r['initial_symbols']]+[v['after'] for v in r['trace']]
  p['length']=plot(list(range(len(lengths))),[series('symbols',lengths,'Weighted symbols','加权符号数')],[0,8,0,100],bi('Merge step / fixed training dictionary','合并步 / 固定训练词典'),bi('Symbols including word boundaries','包含词界的符号数'))
  b['overlap']=bars([bi('Adjacent aa matches','相邻aa匹配'),bi('Actual replacements','实际替换')],[r['overlap']['frequency'],r['overlap']['reduction']],[0,2],bi('One aaa word / first merge','一个aaa / 首次合并'),[BLUE,ORANGE])
  t['heldout']=r['heldout']['lowest'];n.update(initial=lengths[0],final=lengths[-1])
 elif topic=='sentencepiece':
  models=r['models'];keys=['unigram','identity','bpe']
  b['length']=bars([bi('Default Unigram','默认Unigram'),bi('Identity + spaces','identity保留空白'),bi('Default BPE','默认BPE')],[len(models[k]['ids']) for k in keys],[0,7],bi('Tokens / same raw seven-character input','词元数 / 同一七字符原文'),[BLUE,ORANGE,TEAL])
  b['vocab']=bars([bi('Default Unigram','默认Unigram'),bi('Identity + spaces','identity保留空白'),bi('Default BPE','默认BPE')],[models[k]['vocabulary'] for k in keys],[0,48],bi('Vocabulary entries / requested ceiling 48','词表项 / 请求上限48'),[BLUE,ORANGE,TEAL])
  for name,text in [('raw',models['unigram']['text']),('normalized',models['unigram']['decoded'])]:t[name]=['SPACE' if c==' ' else c for c in text]
  n.update(unknown=r['unseen']['unknowns'],records=r['training_sentences'])
 elif topic=='tokenizer-unigram':
  prob=r['probabilities'];b['scores']=bars([bi('One piece: ab','单词片ab'),bi('Two pieces: a | b','两词片a | b')],[prob['ab'],prob['a']*prob['b']],[0,.42],bi('Path scores / sum is 0.42','路径分数 / 和为0.42'),[BLUE,TEAL])
  b['expected']=bars([bi('Piece a','词片a'),bi('Piece b','词片b'),bi('Piece ab','词片ab')],[r['expected'][k] for k in ['a','b','ab']],[0,1],bi('Expected counts / one ab string','期望次数 / 一条ab字符串'))
  p['em']=plot(list(range(len(r['training_nll']))),[series('nll',r['training_nll'],'Corpus total','语料总和')],[0,20,9,14],bi('Fixed-vocabulary EM update','固定词表EM更新'),bi('Negative log marginal / corpus total','负对数边缘量 / 语料总和'))
  n.update(marginal=r['marginal'],posterior=r['posterior_ab'],sample=r['sample_ab_fraction'])
 else:
  x=np.log2(r['size_millions']).tolist()
  p['fit']=plot(x,[series('observed',r['synthetic_loss'],'Synthetic values','合成测量',TEAL),series('fit',r['fitted'],'Floor fit','带下限拟合'),series('zero',r['zero_floor'],'Zero-floor log fit','零下限对数拟合',ORANGE)],[0,7,1,4.5],bi('Log2(size in millions) / fit 0..5','log2（百万规模）/ 用0至5拟合'),bi('Loss / synthetic nats per token','损失 / 合成每词元nat'))
  p['shift']=plot(x[6:],[series('prediction',r['fitted'][6:],'Old prediction','原预测'),series('shifted',r['changed_regime'],'Changed regime','条件改变',ORANGE)],[6,7,1.3,2.0],bi('Held-out log2 sizes / 6 and 7','留出log2规模 / 6与7'),bi('Loss / original fit unchanged','损失 / 原拟合不变'))
  b['error']=bars([bi('Original held-out','原留出'),bi('Changed held-out','改变后的留出')],[r['heldout_rmse'],r['shifted_heldout_rmse']],[0,.32],bi('Held-out RMSE / same old prediction','留出RMSE / 同一原预测'),[TEAL,ORANGE])
  n.update(floor=r['fit']['floor'],alpha=r['fit']['alpha'])
 return audio.drawing.drawing.clean(d)


PANELS={
 'tokenizer-bpe':(('Count, then merge','先计数，再合并'),('Four training words with frequency weights. The end-of-word symbol is included in every length.','四个训练词带频次权重；全部长度都包含词尾标记。'),[('plot','length','Follow the shortening','追踪长度变化'),('bar','overlap','Overlaps cannot both merge','重叠匹配不能都合并'),('tokens','heldout','New word: lowest','新词：lowest')],[('initial','Initial weighted symbols','初始加权符号'),('final','After eight merges','八次合并之后')],('Pair frequency is not always the actual reduction. New words use the saved merge order.','相邻对频次未必等于实际下降；新词使用保存的合并顺序。')),
 'sentencepiece':(('What survives decoding?','解码后还剩什么？'),('Real SentencePiece 0.2.1 models, trained on twelve teaching sentences repeated four times. SPACE marks one ordinary space.','真实SentencePiece0.2.1模型；十二教学句各重复四次。SPACE表示一个普通空格。'),[('tokens','raw','Original characters','原始字符'),('tokens','normalized','Default decoded text','默认解码文本'),('bar','length','Count the output tokens','数输出词元'),('bar','vocab','Same ceiling, different size','同上限，不同实际词表')],[('unknown','Unseen snow character: unknown IDs','未见的雪：未知ID数'),('records','Training records / repeated corpus','训练记录 / 含重复')],('Identity character normalization also needs whitespace preservation. Unknown integer IDs lose surface spelling.','identity字符正规化还需要保留空白；未知整数ID会丢掉表面拼写。')),
 'tokenizer-unigram':(('Add paths before choosing','先加路径，再作选择'),('The vocabulary is a, b, ab with probabilities 0.4, 0.3, 0.3. All bars use exact calculations.','词表a、b、ab概率为0.4、0.3、0.3；全部柱条是精确计算。'),[('bar','scores','Two paths for ab','ab的两条路径'),('bar','expected','Counts need not sum to one','次数不必相加为一'),('plot','em','Fit the fixed vocabulary','拟合固定词表')],[('marginal','Marginal weight for ab','ab的边缘权重'),('posterior','Posterior of the single piece','单词片路径后验'),('sample','Observed fraction / 2000 draws','2000次抽样的实际比例')],('The posterior is normalized over paths of one string. No EOS or string-length model is included.','后验在同一字符串的路径上归一；没有加入EOS或字符串长度模型。')),
 'scaling-laws':(('Test the extrapolation','检验外推'),('Eight synthetic measurements. Fit log2 sizes 0..5; keep 6 and 7 for testing. No language model was trained.','八组合成测量；用log2规模0至5拟合，6与7留出。没有训练语言模型。'),[('plot','fit','Fit six, hide two','拟合六点，留出两点'),('plot','shift','Change the unseen regime','改变未见条件'),('bar','error','The same fit can fail','同一拟合也会失败')],[('floor','Fitted floor / not proven entropy','拟合下限 / 非已证熵'),('alpha','Fitted grid exponent','网格拟合指数')],('The zero-floor curve also uses a different residual objective. Changed-regime points were constructed by adding 0.3.','零下限曲线也采用不同残差目标；改变条件的点是人为各加0.3。'))}


def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic]
 c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的词片计算、真实分词库或合成拟合；不是语言任务基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Article-program token calculations, a real tokenizer library or synthetic fitting; not a language benchmark.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
  else:base.draw_tokens(c,key,d['tokens'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()


def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
  outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,text in outputs.items():
   if path.exists():
    if path.read_text()!=text:raise ValueError('Preserve prior output: '+str(path))
   else:
    with path.open('x') as f:f.write(text)
  print(topic+': four computed SVG variants')


if __name__=='__main__':main()
