"""Six original computed figures from identical 013b bilingual manuscript programs."""
from pathlib import Path
import argparse,contextlib,hashlib,importlib.util,io,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('training_figures',R/'scripts/render-training-data-examples.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
audio,shared=base.audio,base.shared
bi,plot,series,bars,matrix=base.bi,base.plot,base.series,base.bars,base.matrix
BLUE,TEAL,ORANGE=base.BLUE,base.TEAL,base.ORANGE
TOPICS=('context-windows','long-context','kv-cache','multiquery-attention','grouped-query-attention','flash-attention')
def compute(topic,production=False):
 if topic not in TOPICS:raise ValueError('Unknown topic')
 def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-013/drafts-013b/{topic}/{lang}.mdx')
 blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
 if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
 code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
 output=io.StringIO()
 with contextlib.redirect_stdout(output):m.main()
 d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=json.loads(output.getvalue()),numbers={},plots={},bars={},grids={},scope='Original deterministic teaching computations; no trained-language-model or GPU performance replication.')
 r,n,p,b,g=d['result'],d['numbers'],d['plots'],d['bars'],d['grids']
 if topic=='context-windows':
  b['budget']=bars([bi('Document allowance','文档额度'),bi('Original order used','原顺序用量'),bi('Answer-first used','答案优先用量')],[8,r['original']['used'],r['ranked']['used']],[0,8],bi('Whitespace teaching tokens','按空白计的教学词元'))
  g['visible']=matrix(r['mask'],list(map(str,range(6))),list(map(str,range(6))),1,bi('Key position / columns','键位置 / 列'),bi('Query position / local width 3','查询位置 / 局部宽度3'))
  n.update(original_evidence=int(r['answer_visible'][0]),ranked_evidence=int(r['answer_visible'][1]),output_reserve=4)
 elif topic=='long-context':
  rows=r['results'];x=[v['length'] for v in rows]
  p['accuracy']=plot(x,[series(k,[v['accuracy'][k] for v in rows],en,zh,c) for k,en,zh,c in [('full','Full scan','完整扫描',BLUE),('edges','First and last two','只看前后两条',ORANGE),('exact_retrieval','Exact-key retrieval','精确键检索',TEAL)]],[4,12,0,1],bi('Number of records','记录数'),bi('Accuracy / all target positions','正确率 / 遍历目标位置'))
  g['positions']=matrix([[v['edges'] for v in rows[1]['cases']]],['edge'],list(map(str,range(8))),1,bi('Target position / eight records','目标位置 / 八条记录'),bi('Hand-coded edge reader / 1 = correct','手写两端读者 / 1为正确'))
  n.update(worst_at_8=rows[1]['worst_position'],longest_tested=r['longest_all_positions_pass'])
 elif topic=='kv-cache':
  b['work']=bars([bi('All prefix recomputation','逐个前缀重算'),bi('Incremental cache','增量缓存')],[r['projected_positions']['recompute'],r['projected_positions']['cached']],[0,42],bi('Projected position-layer pairs','进行投影的位置—层组合'))
  b['bytes']=bars([bi('32 KV heads','32个KV头'),bi('8 KV heads','8个KV头'),bi('1 KV head','1个KV头')],[m.cache_bytes(1,32,4096,h,128,2)/2**20 for h in [32,8,1]],[0,2048],bi('Logical MiB / fixed other dimensions','逻辑MiB / 其他维度固定'))
  b['error']=bars([bi('Eviction versus full history','淘汰与完整历史'),bi('Eviction versus fresh suffix','淘汰与重算后缀')],[r['evicted_last_error'],r['eviction_vs_recomputed_suffix']],[0,.2],bi('Maximum coordinate error','最大坐标误差'),[ORANGE,TEAL])
  n.update(full_cache_error=r['max_error'])
 elif topic=='multiquery-attention':
  g['weights']=matrix(r['weights_last'],list(map(str,range(4))),list(map(str,range(5))),1,bi('Key position / columns','键位置 / 列'),bi('Last-query weights / one row per head','最后查询权重 / 每行一个头'))
  b['storage']=bars([bi('Shared KV','共享KV'),bi('Physically expanded KV','物理重复KV')],[r['cache_elements_shared'],r['cache_elements_expanded']],[0,80],bi('Stored scalars / five positions','存储标量 / 五位置'))
  n.update(query_heads=r['heads'],kv_heads=r['kv_heads'],weight_difference=r['head_weight_difference'],dense_scores=r['pair_scores'])
 elif topic=='grouped-query-attention':
  rows=r['results'];labels=[bi(f'{v["groups"]} KV groups',f'{v["groups"]}组KV') for v in rows]
  b['storage']=bars(labels,[v['cache_elements'] for v in rows],[0,80],bi('Stored KV scalars','存储KV标量'))
  b['error']=bars(labels,[v['rmse_to_unconverted'] for v in rows],[0,.6],bi('Output RMSE / before uptraining','输出RMSE / 继续训练之前'))
  g['groups']=matrix([[int(j==h//2) for j in range(2)] for h in range(4)],list(map(str,range(4))),['0','1'],1,bi('KV group / columns','KV组 / 列'),bi('Query head / H=4, G=2','查询头 / H=4、G=2'))
  n.update(uptraining_steps=0)
 else:
  rows=r['results'];b['scores']=bars([bi(f'Block {v["block"]}',f'块宽{v["block"]}') for v in rows]+[bi('Dense reference','稠密参照')],[v['peak_score_elements'] for v in rows]+[r['dense_score_elements']],[0,49],bi('Current score entries only','仅当前分数条目'))
  p['error']=plot([v['block'] for v in rows],[series('error',[v['error']*1e16 for v in rows],'Absolute error times 1e16','绝对误差乘1e16')],[1,7,0,3],bi('Key block width','键块宽度'),bi('Float64 difference / scaled units','float64差异 / 已缩放单位'))
  n.update(exact_hand_answer=39/7,final_hand_normalizer=7/4,max_error=max(v['error'] for v in rows))
 return audio.drawing.drawing.clean(d)
PANELS={
'context-windows':(('Where did the evidence go?','证据去哪了？'),('A 14-token teaching request reserves four for output and two for overhead.','14词元教学请求，为输出留4、其他开销留2。'),[('bar','budget','The same limit, different contents','相同上限，不同内容'),('matrix','visible','Direct access is another limit','直接访问是另一种限制')],[('original_evidence','Evidence in original order / 0 or 1','原顺序有证据 / 0或1'),('ranked_evidence','Evidence after reordering / 0 or 1','重排后有证据 / 0或1'),('output_reserve','Reserved output tokens','输出预留词元')],('Inclusion does not guarantee a correct answer. Real tokenizers require actual request accounting.','进入窗口不保证答对；真实分词器须按实际请求计数。')),
'long-context':(('The missing middle is programmed','这里的中间漏检是规则'),('Move one unique key through a complete list. The edge reader deliberately inspects only four end records.','把唯一键移到完整列表各处；两端读者有意只检查前后共四条。'),[('plot','accuracy','Length and position matter separately','长度与位置分开检查'),('matrix','positions','The eight-position audit','八位置检查')],[('worst_at_8','Worst position at length 8','长度8的最差位置'),('longest_tested','Longest tested all-position pass','所有位置通过的最大已测长度')],('Full scan and exact retrieval overlap at 1. This is a controlled harness, not a measured LLM curve.','完整扫描与精确检索在1处重合；这是受控工具，不是实测LLM曲线。')),
'kv-cache':(('Reuse is not lossless eviction','复用不等于无损淘汰'),('Two deterministic attention layers, six inputs. Byte counts use a separate hypothetical configuration.','两层确定性注意力、六输入；字节数另用明确的假设配置。'),[('bar','work','Avoid repeated projections','避免重复投影'),('bar','bytes','Count logical KV contents','计算逻辑KV内容'),('bar','error','Dropping history changes outputs','丢弃历史改变输出')],[('full_cache_error','Full cache versus dense / max error','完整缓存与稠密 / 最大误差')],('MiB excludes weights and allocator overhead. Evicted upper-layer states can retain older information.','MiB不含权重和分配开销；淘汰后的上层状态仍可携带更早信息。')),
'multiquery-attention':(('Shared keys, different questions','键相同，问题不同'),('Four query heads use one key/value set. Each row is a computed last-position attention distribution.','四查询头使用一套键值，每行是算出的最后位置注意力分布。'),[('matrix','weights','The heads need not agree','各头权重不必相同'),('bar','storage','Do not physically repeat KV','不要物理复制KV')],[('query_heads','Query heads','查询头'),('kv_heads','KV heads','KV头'),('weight_difference','Heads 0/1 max weight difference','头0/1最大权重差'),('dense_scores','Allocated dense score entries','分配的稠密分数条目')],('The expanded comparison repeats identical KV, not arbitrary independent MHA projections.','展开参照重复相同KV，不代表任意独立MHA投影。')),
'grouped-query-attention':(('Pooling changes the function','平均会改变函数'),('Mean-pool random KV projections; compare with the original four-head computation. No adaptation training.','对随机KV投影取组均值，与原四头结果比较；未继续训练。'),[('bar','storage','Choose the KV group count','选择KV组数'),('bar','error','Conversion is not identity','转换不是恒等'),('matrix','groups','Two groups for four queries','四查询分为两组')],[('uptraining_steps','Uptraining steps actually run','实际继续训练步数')],('Projection-space averaging does not guarantee preserved attention outputs or language quality.','投影空间取均值，不保证注意力输出或语言质量保持。')),
'flash-attention':(('Rescale, then combine','先换尺度，再合并'),('Exact forward attention compared at four block widths. This is NumPy, not a fused GPU kernel.','四种块宽对比精确前向注意力；这是NumPy，不是融合GPU内核。'),[('bar','scores','Current score block only','仅当前分数块'),('plot','error','Only floating-point differences','浮点差异量级')],[('exact_hand_answer','Hand example / 39 divided by 7','手算例 / 39除以7'),('final_hand_normalizer','Hand normalizer / 7 divided by 4','手算分母 / 7除以4'),('max_error','Maximum actual output difference','实际最大输出差')],('Masks and diagnostic traces consume additional memory. These bars are not measured process peaks.','掩码和诊断轨迹另占内存；柱形不是实测进程峰值。'))}
def render(topic,d,zh,mobile):
 title,intro,panels,numbers,ending=PANELS[topic];c=audio.AudioFigure(360 if mobile else 640,title[zh],zh)
 c.parts[1]=c.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的上下文与注意力教学计算；非语言模型或GPU基准。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Context and attention computations from the article program; not an LLM or GPU benchmark.')
 c.para(intro[zh])
 for kind,key,en,cn in panels:
  c.heading(en,cn)
  if kind=='plot':c.chart(key,d['plots'][key])
  elif kind=='bar':shared.draw_bars(c,key,d['bars'][key])
  else:base.base.base.draw_matrix(c,key,d['grids'][key])
 for key,en,cn in numbers:c.number(d,key,en,cn)
 c.para(ending[zh]);return c.finish()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');a=parser.parse_args()
 for topic in TOPICS:
  d=compute(topic,a.production);folder=R/'public/examples/generative'/topic;folder.mkdir(parents=True,exist_ok=True)
  outputs={folder/'data.json':json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'}
  for lang in ['en','zh']:
   for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
  for path,text in outputs.items():
   if path.exists():assert path.read_text()==text,('Preserve prior output before change',path)
   else:
    with path.open('x') as f:f.write(text)
  print(topic+': four computed SVG variants')
if __name__=='__main__':main()
