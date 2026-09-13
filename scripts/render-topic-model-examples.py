"""Compute topic-model/LDA figures from exact bilingual MDX, with no fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,re,types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-language-task-examples.py');drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
TOPICS=('topic-models','latent-dirichlet-allocation');BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY

def compute(topic,production=False):
 def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011b/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d={'programSHA256':hashlib.sha256(code.encode()).hexdigest(),'result':m.demo(),'metrics':{},'traces':{},'scope':'Original synthetic calculations from the current article program; not corpus performance or human interpretation scores.'};r=d['result'];v=d['metrics']
 if topic=='topic-models':
  d['topWords']=[sorted(range(len(row)),key=lambda j:(-row[j],j))[:3] for row in r['phi']]
  for k,indices in enumerate(d['topWords']):
   for w in indices:v[f'word:{k}:{w}']=r['phi'][k][w]
  v.update(hand0=r['hand']['responsibilities'][0][0][0],hand1=r['hand']['responsibilities'][0][0][1],model_ppl=r['held_out']['perplexity'],baseline_ppl=r['unigram']['perplexity'])
  d['traces']['negative_log_likelihood']=[-x for x in r['log_likelihood']]
 else:
  docs=[[0,0,1],[1]];ids,w,a,b=m.prepare(docs,2,2);nd,nw=m.tables(ids,w,np.array([0,0,1,1]),2,2,2);d['withoutRemoval']=m.local(nd,nw,0,0,a,b).tolist()
  v.update(removed=r['hand_conditional'][0],not_removed=d['withoutRemoval'][0],prediction_mean=r['label_switching']['mean_of_predictions'][0][0],parameter_mean=r['label_switching']['product_of_mean_parameters'][0][0])
  for i in range(4):
   v[f'exact:{i}']=r['exact']['posterior_predictive'][0][i];v[f'sample:{i}']=r['sample']['posterior_predictive'][0][i]
  d['traces']['negative_log_joint']=[-x for x in r['sample']['log_joint_trace']]
 return d

def render(topic,d,zh,mobile):
 r=d['result'];v=d['metrics'];c=drawing.Figure(360 if mobile else 640,('Mixed words, mixed documents' if not zh else '词分布混合成一篇文档') if topic=='topic-models' else ('Remove, sample, then average' if not zh else '先移除，再采样，最后平均'),zh);t=c.choose
 if topic=='topic-models':
  c.para(t('Six invented notes; two topics; ordinary EM.','六篇虚构笔记、两个主题、普通EM。'))
  c.heading('Top three words per topic','每个主题概率最高的三个词')
  for k,indices in enumerate(d['topWords']):
   for i in indices:
    key=f'word:{k}:{i}';c.metric(t(f'Topic {k}: ',f'主题{k}：')+r['vocabulary'][i],v[key],1,key,BLUE if k==0 else TEAL)
  c.para(t('Probability scale 0–1. Three words are shown per topic; each full six-word row sums to1. Topic numbers are arbitrary.','概率标尺0—1；每个主题只显示三个词，完整六词分布的和为1。编号没有固定含义。'))
  c.heading('A hand-checkable E-step','可以手算的E步')
  c.para('theta=[0.6,0.4]; X=[2,1]','mono')
  for key,label in [('hand0',t('Topic0, word0: 12/13','主题0、词0：12/13')),('hand1',t('Topic0, word1: 1/4','主题0、词1：1/4'))]:c.metric(label,v[key],1,key)
  c.para(t('Next theta: [109/156,47/156]. Repeated words contribute repeated counts.','下一次theta：[109/156,47/156]；重复词要贡献重复计数。'))
  c.heading('Observed negative log likelihood','已观察数据的负对数似然')
  values=d['traces']['negative_log_likelihood'];c.para(f'{values[0]:.6f} → {values[-1]:.6f}','mono');c.trace(values,c.y,50,'negative_log_likelihood');c.y+=155
  c.heading('Five separate target tokens','另外五个目标词元')
  for key,label in [('model_ppl',t('pLSA fold-in','pLSA fold-in')),('baseline_ppl',t('Corpus unigram','语料一元基线'))]:c.metric(label,v[key],8,key,BLUE if key=='model_ppl' else GRAY)
  c.para(t('Perplexity scale 0–8; lower is better on this fixed split. Target words do not enter fold-in. No real-corpus claim.','困惑度标尺0—8；在这个固定划分上越小越好。目标词不参与fold-in，不声称真实语料成绩。'))
 else:
  c.para(t('Three invented documents, eight tokens, two topics.','三篇虚构文档、八个词元、两个主题。'))
  c.heading('Leave the current token out','条件计数要排除当前词')
  c.para(t('Separate hand case: probability of topic0.','独立手算例子：主题0的概率。'))
  c.metric(t('Remove it: 9/11','正确移除：9/11'),v['removed'],1,'removed')
  c.metric(t('Wrong: include it, 25/28','错误保留：25/28'),v['not_removed'],1,'not_removed',ORANGE)
  c.heading('A possible next word in doc0','文档0可能出现的下一个词')
  for i,word in enumerate(r['vocabulary']):
   for key,label in [(f'exact:{i}',t('exact','精确')),(f'sample:{i}',t('sample','采样'))]:c.metric(word+' / '+label,v[key],1,key,TEAL if key.startswith('exact') else BLUE)
  c.para(t(f'Exact: {r["exact"]["states"]} assignments; sample: {r["sample"]["kept"]} retained states. These are inference estimates, not held-out accuracy.','精确枚举256份分配；采样保留70份状态。这里比较推断，不是未见测试准确率。'))
  c.heading('Average the complete prediction','平均每次完整的预测')
  c.para(t('A constructed label-swap example; probability of word0:','构造的标签交换例子；词0概率：'))
  c.metric(t('Mean of predictions: .82','平均预测：.82'),v['prediction_mean'],1,'prediction_mean',TEAL)
  c.metric(t('Wrong product of means: .5','错误乘平均参数：.5'),v['parameter_mean'],1,'parameter_mean',ORANGE)
  c.para(t('Paired label swaps preserve theta @ phi. Averaging unrelated topic rows loses the pairing. All bars use scale0–1.','配对交换编号不改变theta @ phi；分别平均不对应的主题行会丢失配对。所有条形标尺0—1。'))
  c.heading('Sampling can move downhill','采样允许对数联合下降')
  values=d['traces']['negative_log_joint'];maximum=math.ceil(max(values));c.para(t('Negative log joint below; upward moves are allowed. A trace cannot certify mixing.','下图画负对数联合，允许上升；轨迹不能证明充分混合。'));c.trace(values,c.y,maximum,'negative_log_joint');c.y+=155
 c.para(t('Read the assumptions and independent checks in the article.','请结合正文假设和独立检查阅读。'))
 return c.finish()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--production',action='store_true');args=p.parse_args()
 for topic in TOPICS:
  d=compute(topic,args.production);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
  if path.exists():
   if not drawing.drawing.equivalent(d,json.loads(path.read_text())):raise ValueError('Changed numeric data must be preserved: '+str(path))
  else:
   with path.open('x') as out:json.dump(d,out,ensure_ascii=False,indent=2,allow_nan=False);out.write('\n')
  for lang in ('en','zh'):
   for mobile in (False,True):(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
  print(topic+': four SVGs from current bilingual program')
if __name__=='__main__':main()
