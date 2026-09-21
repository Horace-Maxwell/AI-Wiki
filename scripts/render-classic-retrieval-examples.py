"""Computed classic retrieval figures; explicit JSON normalization preserves integer-ID output semantics."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('information-retrieval','inverted-index','boolean-retrieval','bm25','vector-space-retrieval')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013i/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(json.dumps(m.demo(),allow_nan=False)),numbers={},plots={},bars={},grids={},scope='Nine original document fragments and explicit lexical algorithms; no learned retriever or public benchmark.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='information-retrieval':
  b['repair']=bars([bi('File order','文件顺序'),bi('Literal words','字面词项'),bi('Normalized words','归一词项')],[r['results'][k]['cutoffs']['4']['recall_at_k'] for k in ['file_order','lexical','normalized']],[0,1],bi('Repair need / recall at 4','维修需求 / 前4召回'),[ORANGE,BLUE,TEAL]);b['cycle']=bars([bi('Literal words','字面词项'),bi('Normalized words','归一词项')],[r['ambiguous_cycle'][k]['metrics']['recall_at_k'] for k in ['literal','normalized']],[0,1],bi('Cell-cycle need / recall at 2','细胞周期需求 / 前2召回'),[TEAL,ORANGE]);n.update(ceiling=r['lexical_top3_recall_ceiling'])
 elif topic=='inverted-index':
  b['counts']=bars([bi('Cable documents','含cable的文档'),bi('Cable positions','cable出现位置')],[len(r['postings']['cable']),sum(len(x['positions']) for x in r['postings']['cable'])],[0,6],bi('Different counting units','不同计数单位'),[BLUE,TEAL]);b['bytes']=bars([bi('Four 32-bit IDs','四个32位编号'),bi('Encoded gaps','编码间隔')],[r['uncompressed_docid_bytes'],r['encoded_docid_bytes']],[0,16],bi('Document IDs only / bytes','仅文档编号 / 字节'),[ORANGE,TEAL]);n.update(phrase_starts=len(r['repeated_term_phrase']['5']),positions=r['positions'])
 elif topic=='boolean-retrieval':
  b['parentheses']=bars([bi('Default precedence','默认优先级'),bi('Grouped OR','OR加括号')],[len(r['results'][k]) for k in ['bicycle OR brake AND cable','(bicycle OR brake) AND cable']],[0,6],bi('Matching document count','匹配文档数'),[BLUE,ORANGE]);b['plans']=bars([bi('Shortest first','最短表优先'),bi('Longest first','最长表优先')],[r['plans'][k]['comparisons'] for k in ['shortest_first','longest_first']],[0,8],bi('ID comparisons / same AND query','同一AND查询 / 编号比较次数'),[TEAL,ORANGE]);n.update(result_count=len(r['plans']['shortest_first']['result']))
 elif topic=='bm25':
  p['saturation']=plot(r['tf_axis'],[series(k,r['saturation'][k],'k1 = '+k,'k1 = '+k,c) for k,c in [('0',BLUE),('1.2',TEAL),('3.0',ORANGE)]],[0,20,0,4],bi('Term count / length 20','词频 / 长度20'),bi('Saturating TF factor / b = 0','饱和TF因子 / b = 0'));p['length']=plot(r['length_axis'],[series(k,r['length_effect'][k],'b = '+k,'b = '+k,c) for k,c in [('0',BLUE),('0.75',TEAL),('1.0',ORANGE)]],[2,32,0,2],bi('Document token length','文档词元长度'),bi('TF factor / count 2, mean length 8','TF因子 / 词频2、均长8'));n.update(nonempty=r['nonempty_documents'],average=r['average_length'])
 else:
  b['ranking']=bars([bi('Record 0','记录0'),bi('Record 5','记录5'),bi('Record 7','记录7'),bi('Synonym record 4','同义记录4')],[r['scores'][i] for i in [0,5,7,4]],[0,1],bi('Lexical cosine score','词项余弦分数'),[BLUE,TEAL,BLUE,ORANGE]);p['geometry']=plot([x['scale'] for x in r['geometry']],[series(k,[x[k] for x in r['geometry']],en,zh,c) for k,en,zh,c in [('dot','Raw dot product','原始内积',ORANGE),('cosine','Cosine','余弦',TEAL)]],[.5,4,0,4],bi('Positive vector multiplier','向量正乘数'),bi('Compare with query (1,0)','与查询(1,0)比较'));n.update(vocabulary=len(r['vocabulary']))
 return audio.drawing.drawing.clean(d)
PANELS={
'information-retrieval':(('Words and needs differ','词语与需求不同'),('The same vocabulary map helps repairs and hurts a cell-cycle query.','同一词汇映射帮助维修检索，却伤害细胞周期查询。'),[('bar','repair','A missed synonym','漏掉的同义表达'),('bar','cycle','A meaning collision','词义碰撞')],[('ceiling','Recall ceiling / three candidates','三个候选 / 召回上限')],('These relevance labels are authored. A reranker cannot recover an absent candidate.','相关性标签是设定的；重排器找不回缺失候选。')),
'inverted-index':(('One term, several positions','一个词，多个位置'),('Four documents contain cable, but the word occurs six times.','四篇文档含cable，这个词共出现六次。'),[('bar','counts','Presence is not frequency','出现不等于频率'),('bar','bytes','Encode small gaps','编码小间隔')],[('phrase_starts','Cable cable / starts in record 5','cable cable / 记录5起点数'),('positions','All indexed token positions','全部索引词元位置数')],('The byte comparison excludes dictionary, positions and Python object overhead.','字节比较不含词典、位置及Python对象开销。')),
'boolean-retrieval':(('Parentheses change meaning','括号改变含义'),('Execution order can change work while keeping an intersection unchanged.','执行顺序能改变工作量，同时保留同一交集。'),[('bar','parentheses','Two meanings','两种含义'),('bar','plans','One meaning, two plans','同一含义，两种计划')],[('result_count','Results / either AND plan','任一AND计划 / 结果数')],('Comparison counts are not latency measurements. Negation uses a declared live universe.','比较次数不是延迟实测；否定使用明确的存活全集。')),
'bm25':(('Repeat, but with less gain','重复，却逐渐少加分'),('Change one factor at a time; the corpus has eight nonempty records.','一次改变一个因子；语料有八条非空记录。'),[('plot','saturation','Frequency saturation','词频饱和'),('plot','length','Length normalization','长度归一')],[('nonempty','Nonempty fields','非空字段数'),('average','Corpus mean token length','语料平均词元长度')],('Positive IDF, unique query terms and exact lengths are explicit choices, not every engine.','正IDF、查询去重及精确长度是明确选择，不代表所有引擎。')),
'vector-space-retrieval':(('Length versus direction','长度与方向'),('Records 0 and 7 share word counts but not word order.','记录0和7词频相同，词序不同。'),[('bar','ranking','Rank lexical vectors','排序词项向量'),('plot','geometry','Scale a formed vector','缩放已形成的向量')],[('vocabulary','Lexical coordinates','词项坐标数')],('Cosine removes uniform vector scale, not ambiguity or missing vocabulary.','余弦消除统一向量缩放，不消除歧义或缺失词汇。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创小语料检索计算；不是公共基准性能。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original small-corpus retrieval calculations from the article program; not public benchmark performance.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  else:shared.draw_bars(c,key,d['bars'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--production',action='store_true');a=p.parse_args()
 for topic in TOPICS:
  d=compute(topic,a.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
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
