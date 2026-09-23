"""Compute seven RAG-system figures from the actual paired manuscript programs."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rag_drawing_base',R/'scripts/render-vector-index-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,bars=base.bi,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('vector-databases','chunking','query-expansion','rag','rag-evaluation','graph-rag','retrieval-feedback')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014b/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(json.dumps(m.demo(),allow_nan=False)),numbers={},plots={},bars={},grids={},scope='Original finite teaching computations, not a public benchmark or deployed RAG service.')
 r,n,b=d['result'],d['numbers'],d['bars']
 if topic=='vector-databases':
  b['rows']=bars([bi('Before','更新前'),bi('Updated','更新后'),bi('Reopened','重开文件'),bi('Backup','独立备份')],r['public_counts'],[0,2],bi('Visible public records','可见公开记录数'),[BLUE,BLUE,ORANGE,TEAL])
  b['distance']=bars([bi(x[1],x[1]) for x in r['updated']],[x[0] for x in r['updated']],[0,4],bi('Updated squared distance','更新后的平方距离'),[TEAL,BLUE]);n['remaining']=len(r['restarted'])
 elif topic=='chunking':
  labels=[bi('Fixed windows','固定窗口'),bi('Overlap','重叠窗口'),bi('Sentences','句子')]
  for key,field,label in [('full','coverage',bi('Full-index coverage','完整索引覆盖')),('budget','budget_coverage',bi('Coverage at budget 16','预算16内覆盖'))]:b[key]=bars(labels,[x[field] for x in r['methods']],[0,1],label,[ORANGE,BLUE,TEAL])
  n.update(original=r['original_tokens'],overlap=r['methods'][1]['stored_tokens'])
 elif topic=='query-expansion':
  b['recall']=bars([bi('Original','原查询'),bi('Curated','人工扩展'),bi('Pseudo feedback','伪反馈')],[x['recall_at_2'] for x in r['trials']],[0,1],bi('Recall at 2','前2召回'),[BLUE,TEAL,ORANGE])
  b['scores']=bars([bi('Doc '+str(i),'文档'+str(i)) for _,i in r['trials'][2]['ranking']],[s for s,i in r['trials'][2]['ranking']],[0,1],bi('Cosine after wrong feedback','错误反馈后的余弦'),[ORANGE,ORANGE,BLUE,BLUE]);n['relevant']=len(r['relevant'])
 elif topic=='rag':
  labels=[bi(k,k) for k in r['ambiguous_sequence']]
  b['sequence']=bars(labels,list(r['ambiguous_sequence'].values()),[0,.5],bi('Answer probability','答案概率'),[TEAL,ORANGE,ORANGE,TEAL])
  b['token']=bars(labels,list(r['ambiguous_token'].values()),[0,.5],bi('Answer probability','答案概率'),[TEAL,ORANGE,ORANGE,TEAL]);n.update(initial=r['loss'][0],trained=r['loss'][1])
 elif topic=='rag-evaluation':
  labels=[bi('Grounded','有据'),bi('Stale','过期'),bi('Unsupported','无据猜中'),bi('Mixed','混合')]
  for key,field,label in [('faithful','faithfulness',bi('Context-supported claims','上下文支持比例')),('correct','correctness',bi('True claims in this fixture','本例真实断言比例'))]:b[key]=bars(labels,[x[field] for x in r['cases'][:4]],[0,1],label,[TEAL,BLUE,ORANGE,BLUE])
  n.update(low=r['illustrative_wilson'][0],high=r['illustrative_wilson'][1])
 elif topic=='graph-rag':
  b['coverage']=bars([bi('Local at A','A的局部'),bi('Both groups + bridge','两组加桥')],r['source_coverage'],[0,1],bi('Graph source-ID coverage','图来源ID覆盖'),[BLUE,TEAL])
  b['sources']=bars([bi('ABC internal','ABC组内'),bi('DEF internal','DEF组内'),bi('Shared bridge','共享桥')],[len(x['internal_sources']) for x in r['communities']]+[len(r['communities'][0]['bridge_sources'])],[0,3],bi('Distinct source IDs','不同来源ID数'),[BLUE,TEAL,ORANGE]);n.update(partitions=r['partitions'],modularity=r['modularity'])
 else:
  labels=[bi('Ambiguous name','歧义名'),bi('Animal habitat','动物栖息地'),bi('Engine','发动机')]
  b['explicit']=bars(labels,r['explicit'],[0,3],bi('Updated query weight','更新查询权重'),[BLUE,TEAL,ORANGE]);b['wrong']=bars(labels,r['pseudo_wrong'],[0,3],bi('Updated query weight','更新查询权重'),[BLUE,TEAL,ORANGE])
  n.update(background_before=r['empirical'][0],background_after=r['topic'][0])
 return audio.drawing.drawing.clean(d)

PANELS={
 'vector-databases':(('Records have a lifecycle','记录也有生命周期'),('An update, a deletion and a real file reopening.','实际更新、删除，并关闭重开文件。'),[('rows','Live versus backup','当前库与备份'),('distance','Filter before ranking','先过滤，再排序')],[('remaining','Public rows after reopening','重开后的公开行数')],('The tenant field is a filter, not authentication.','租户字段是过滤，不是身份认证。')),
 'chunking':(('Overlap spends the budget','重叠会花掉预算'),('The same 16 whitespace units, split three ways.','同样16个空白单元，采用三种切分。'),[('full','Evidence in the index','索引中的证据'),('budget','Evidence after packing','装入后的证据')],[('original','Original whitespace units','原文空白单元'),('overlap','Stored with overlap','重叠存储单元')],('Source-order packing; these are not model-token counts.','按原文顺序装入；不是模型词元计数。')),
 'query-expansion':(('When expansion drifts','扩展偏离了问题'),('The intended sense is the animal, not the car.','信息需求是动物，而不是汽车。'),[('recall','Which animal docs return?','找回哪些动物文档？'),('scores','Wrong sense ranks higher','错误词义排得更高')],[('relevant','Relevant authored documents','原创相关文档数')],('Designed lexical counterexample; no HyDE model was run.','设计的词法反例；未运行HyDE模型。')),
 'rag':(('One answer, two mixtures','同一答案，两种混合'),('Equal document priors. 00 = Tuesday/noon; 11 = Friday/dusk. Other pairs mix them.','两文档先验各半。00为周二/中午，11为周五/傍晚；另两项混合搭配。'),[('sequence','One document per answer','整段答案共享文档'),('token','Mix at each position','各位置分别混合')],[('initial','Initial training loss','初始训练损失'),('trained','Loss after 300 updates','300次更新后损失')],('A trained finite generator with fixed retrieval priors; not an LLM.','固定检索先验的有限训练生成器；不是LLM。')),
 'rag-evaluation':(('Faithful can still be wrong','忠实也可能答错'),('Truth and context are independently annotated in this fixture.','本例独立标注事实与上下文。'),[('faithful','Follow the context','符合上下文'),('correct','Match the current truth','符合当前事实')],[('low','8/10 Wilson lower endpoint','8/10 Wilson下端点'),('high','8/10 Wilson upper endpoint','8/10 Wilson上端点')],('The interval is a separate iid example, not uncertainty for these cases.','区间属于独立的同分布采样例，不是这些案例的不确定性。')),
 'graph-rag':(('Do not lose the bridge','别把桥丢掉'),('Two communities cover all nodes; their internal edges miss one source.','两组覆盖全部节点，组内边仍漏一项来源。'),[('coverage','Local versus global','局部与全局'),('sources','Keep relation evidence','保留关系证据')],[('partitions','Enumerated partitions','枚举分区数'),('modularity','Best modularity','最优模块度')],('Authored graph and exact enumeration; no Leiden or LLM extraction.','原创图与精确穷举；未运行Leiden或LLM抽取。')),
 'retrieval-feedback':(('Judgment changes direction','判断改变方向'),('The same initial query can move toward an animal or an engine.','同一查询，可移向动物，也可移向发动机。'),[('explicit','Explicit positive/negative','明确正负判断'),('wrong','Wrong pseudo-positive','错误的伪正例')],[('background_before','Common-word empirical share','常见词经验占比'),('background_after','EM topic share after 100 steps','100步EM后主题占比')],('EM numbers are a separate three-word feedback calculation.','EM数字属于另一个三词反馈计算。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创检索与RAG计算；非公共基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original retrieval and RAG computations; not public benchmarks.')
 c.para(intro[zh])
 for key,en,cn in panels:c.heading(en,cn);shared.draw_bars(c,key,d['bars'][key])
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
