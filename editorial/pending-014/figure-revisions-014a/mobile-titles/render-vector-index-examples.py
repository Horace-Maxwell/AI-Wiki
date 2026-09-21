"""Computed vector-index figures; explicit JSON normalization preserves integer-ID output semantics."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('finetuning_drawing',R/'scripts/render-finetuning-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars=base.bi,base.plot,base.series,base.bars
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('late-interaction','ann-search','hnsw','product-quantization')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014a/{topic}/{l}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(json.dumps(m.demo(),allow_nan=False)),numbers={},plots={},bars={},grids={},scope='Original fixed-vector matching, trained coarse index, incremental HNSW and product quantizer; no public benchmark reproduction.')
 r,n,p,b=d['result'],d['numbers'],d['plots'],d['bars']
 if topic=='late-interaction':
  labels=[bi('Two exact matches','两个精确匹配'),bi('One diagonal token','一个对角词元'),bi('One exact match','一个精确匹配')]
  b['maxsim']=bars(labels,r['maxsim'],[0,2],bi('Sum of token maxima','词元最大值之和'),[TEAL,BLUE,ORANGE]);b['pooled']=bars(labels,r['pooled_cosine'],[0,1],bi('Cosine after mean pooling','平均池化后余弦'),[TEAL,BLUE,ORANGE]);n.update(masked=r['negative_masked'],unsafe=r['unsafe_zero_padding'])
 elif topic=='ann-search':
  axis=[x['probes'] for x in r['rows']]
  p['recall']=plot(axis,[series('recall',[x['recall_at5'] for x in r['rows']],'Neighbor recall','邻居召回',TEAL)],[1,8,0,1],bi('Probed coarse cells','探查粗分区数'),bi('Exact-neighbor recall at 5','精确邻居前5召回'))
  p['work']=plot(axis,[series('work',[x['mean_vector_distances']+x['centroid_distances'] for x in r['rows']],'Index distances','索引距离次数',BLUE),series('exact',[r['exact_vector_distances']]*4,'Exact scan','精确扫描',ORANGE)],[1,8,0,180],bi('Probed coarse cells','探查粗分区数'),bi('Mean distance evaluations','平均距离计算次数'));n.update(filtered_before=len(r['filtered_pre']),filtered_after=len(r['filtered_post']))
 elif topic=='hnsw':
  axis=[x['ef'] for x in r['rows']]
  p['recall']=plot(axis,[series('recall',[x['recall_at5'] for x in r['rows']],'Neighbor recall','邻居召回',TEAL)],[5,120,0,1],bi('Bottom-layer ef','底层ef'),bi('Exact-neighbor recall at 5','精确邻居前5召回'))
  p['work']=plot(axis,[series('calls',[x['mean_distance_calls'] for x in r['rows']],'All query layers','全部查询层',BLUE),series('scan',[120]*4,'Exact scan','精确扫描',ORANGE)],[5,120,0,150],bi('Bottom-layer ef','底层ef'),bi('Mean distance calls','平均距离调用'));n.update(layers=len(r['levels']),build=r['build_distance_calls'])
 else:
  axis=[x['ideal_bits'] for x in r['rows']]
  p['recall']=plot(axis,[series('adc',[x['adc_recall_at5'] for x in r['rows']],'ADC / original query','ADC / 原查询',TEAL),series('sdc',[x['sdc_recall_at5'] for x in r['rows']],'SDC / quantized query','SDC / 量化查询',ORANGE)],[3,24,0,1],bi('Ideal bits / vector','每向量理论位数'),bi('Exact-neighbor recall at 5','精确邻居前5召回'))
  b['memory']=bars([bi('Raw database','原数据库')]+[bi('m = '+str(x['parts']),'m = '+str(x['parts'])) for x in r['rows']],[r['original_database_bytes']]+[x['code_bytes']+x['codebook_bytes'] for x in r['rows']],[0,8192],bi('Bytes / codes plus codebooks','字节 / 编码加码本'),[ORANGE,BLUE,BLUE,TEAL,TEAL]);n.update(codebook=r['rows'][0]['codebook_bytes'])
 return audio.drawing.drawing.clean(d)
PANELS={'late-interaction': (('Keep the two matches apart', '把两种匹配分开保留'), ('Mean pooling ties two documents that MaxSim separates.', '平均池化使两篇文档并列，MaxSim将它们区分。'), [('bar', 'maxsim', 'Match before reducing', '先匹配，再归约'), ('bar', 'pooled', 'Average before matching', '先平均，再匹配')], [('masked', 'Negative match / correct mask', '负匹配 / 正确掩码'), ('unsafe', 'Unsafe zero-padding result', '错误零补齐结果')], ('Authored token vectors; this is not a trained ColBERT model.', '人为词元向量；不是训练后的ColBERT模型。')), 'ann-search': (('Search work and missed neighbors', '搜索工作与遗漏邻居'), ('Eight trained coarse cells; 160 stored vectors and 24 separate queries.', '八个训练粗分区；160库向量与另外24条查询。'), [('plot', 'recall', 'Recover the exact top five', '找回精确前五'), ('plot', 'work', 'Count centroids too', '中心比较也要计数')], [('filtered_before', 'Filter before ranking / results', '先过滤再排名 / 结果数'), ('filtered_after', 'Filter after top five / results', '前五之后再过滤 / 结果数')], ('Measured distance counts, not latency. Filter example uses all cells.', '实计距离次数，不是延迟；过滤例使用全部分区。')), 'hnsw': (('ef is not a visit counter', 'ef不是访问计数器'), ('A real graph is built before the 20 query searches.', '先构建真实图，再搜索20条查询。'), [('plot', 'recall', 'Widen the retained result set', '扩大保留结果集'), ('plot', 'work', 'Upper layers also cost work', '上层同样需要工作')], [('layers', 'Stored graph layers', '实际图层数'), ('build', 'Construction distance calls', '建图距离调用')], ('This small graph can visit more distances than a full scan when ef is large.', 'ef较大时，这张小图的距离计算可能多于全扫描。')), 'product-quantization': (('Small codes, changed neighbors', '编码变小，邻居会变'), ('Increasing subspaces spends more bits in this comparison.', '本对照增加子空间时，也花费了更多编码位。'), [('plot', 'recall', 'Keep or quantize the query', '查询保留原值或量化'), ('bar', 'memory', 'Count the stored arrays', '核算实际数组存储')], [('codebook', 'Shared codebooks / bytes', '共享码本 / 字节')], ('uint8 codes are not bit-packed. IDs and container overhead are excluded.', 'uint8未做位打包；未计编号与容器开销。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的原创向量索引计算；不是公共基准性能。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Original vector-index computations; not public benchmark performance.')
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
