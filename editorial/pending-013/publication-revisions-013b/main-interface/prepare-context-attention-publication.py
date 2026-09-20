"""Prepare six self-contained production suites and an exact 013b candidate."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';settings=json.loads((P/'settings-013b.json').read_text());topics=tuple(settings)
def write(name,text):
 with (R/name).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'").replace('equivalent(self,m.demo(),','equivalent(self,actual_output(),')
count=12
for (topic,data),alias in zip(settings.items(),['cw','lc','kv','mq','gq','fb']):
 lines=len((P/f"preflight-013b/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-013').replace('KIND="concept"','KIND='+repr(data['kind']))
 h+='''import contextlib,io

def actual_output():
    output=io.StringIO()
    with contextlib.redirect_stdout(output):m.main()
    return json.loads(output.getvalue())

def other_article(topic):
    path=ROOT/f'src/content/articles/en/{topic}.mdx'
    module=types.ModuleType(topic)
    exec(compile(program(path.read_text()),str(path),'exec'),module.__dict__)
    return module

'''
 if topic=='multiquery-attention':h+="gq=other_article('grouped-query-attention')\n\n"
 if topic=='grouped-query-attention':h+="mq=other_article('multiquery-attention')\n\n"
 algorithm=node('editorial/pending-013/preflight-013b/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==84,count
write('tests/test_context_attention_figure_bindings_ml_articles.py','''"""Twelve numeric and geometry checks execute production MDX exclusively."""
class ProductionContextAttentionFigureChecks(__import__('test_context_attention_figures').ContextAttentionFigureChecks):
    production=True
''')
methods={
'context-windows':'Single AI author read Transformer-XL sections3.1–3.2/opening3.3 and Lost in the Middle PDF2–3. Six paired equations and four explained exercises; original whitespace-token budget planner, exact-fit boundaries, reorder evidence counterexample and local-mask counts. Capacity, direct access and effective use distinguished. No service token-limit or learned-model performance claim.',
'long-context':'Single AI author read Lost in the Middle Figure1/section2.1/PDF2–3 and Transformer-XL recurrence. Six paired equations and four explained exercises. Controlled unique-key fixtures, complete position sweep, full/edge/exact-retrieval baselines, missing/ambiguous key behavior and exact accuracy formula. Edge bias intentionally programmed, not an LLM replication or universal failure law.',
'kv-cache':'Single AI author read Shazeer v1 incremental attention and PagedAttention v1 PDF3–4/sections2.1–3.1. Six paired equations and four explained exercises. Original two-layer causal attention checked against every full prefix, future invariance, exact logical bytes, eviction and recomputed-suffix counterexample. Engineering article; no GPU allocator, paging kernel or throughput reproduction.',
'multiquery-attention':'Single AI author read Shazeer v1 sections2.4/3–3.1/PDF4–6 and GQA PDF1–2. Six paired equations and four explained exercises. Original shared-KV computation verified by scalar loops and expanded tied-parameter reference, distinct query weights, first-token equality and cache dimensions. Not arbitrary MHA checkpoint equivalence or trained-model benchmark.',
'grouped-query-attention':'Single AI author read GQA sections2–3.1/PDF1–2 and Shazeer MQA. Six paired equations and four explained exercises. Exact head mapping, GQA endpoints, mean-pooling stationary condition and special tied-projection equivalence checked; random conversion errors measured with zero uptraining. Authors extra5% condition is not a general adaptation guarantee.',
'flash-attention':'Single AI author visually read FlashAttention v1 PDF4–6/sections2.2–3.2/Algorithm1/Theorems1–2; reused exact Attention-v5 source. Seven paired equations and four explained exercises. Online m/l/u recurrence, dense/blocked equivalence, causal/random/full masks, partial tiles, extreme scores and 39/7 oracle verified. Stored masks/traces preclude whole-program linear-memory claim; no CUDA timing or backward replication.'}
cn=[
'核输入/输出预算、真实分词与教学空白词元区别、装入证据与回答正确分离；可见矩阵只表示单层直接访问。',
'核长度与位置分开控制、1/.5/1/3及最差位置、唯一键和无歧义目标；两端偏置为手写规则，不伪装真实LLM曲线。',
'核两层因果归纳、逐前缀与未来不变、42/12投影组合、2GiB/512MiB逻辑容量、淘汰与后缀重算差别；保留engineering类型。',
'核共享KV的轴、独立标量循环、不同查询产生不同分布、首位置相同及20/80标量；等价仅限绑定参数参照。',
'核0/0/1/1映射、G=1/H端点、均值最小二乘与非零输出误差；未继续训练，不能从参数距离推断语言质量。',
'核在线最大值/分母/分子尺度、39/7及极端分数、部分/全空mask约定；IO界与二次算术区分，诊断轨迹不当作线性内存证据。']
s=(R/'scripts/publish-training-data-013a.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS={}\n'+s[b:]
s=re.sub(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M)
for a,b in [('013a','013b'),('==41','==72'),("len(browser['results'])==18","len(browser['results'])==36"),('==47','==84'),("topic=='data-deduplication'","topic=='kv-cache'"),('all three teaching programs','all six teaching programs'),('render-training-data-examples','render-context-attention-examples'),('test_training_data_figures','test_context_attention_figures'),('test_training_data_figure_bindings','test_context_attention_figure_bindings'),("len(rows)==3 and len(seen)==6 and reused=={'scaling-hoffmann-2022-v1','scaling-kaplan-2020-v1','pretraining-gpt3-neurips2020'}","len(rows)==6 and len(seen)==7 and reused=={'attention-original-v5'}"),('Registered three topics and three new sources; reused three unchanged objects','Registered six topics and six new sources; reused one unchanged object')]:s=s.replace(a,b)
s=s.replace('import argparse,ast,','import argparse,ast,contextlib,io,')
s=s.replace("        assert snapshot['programSHA256']==sha(code.encode()) and same(json.loads(json.dumps(module.demo(),allow_nan=False)),snapshot['result'])","        output=io.StringIO()\n        with contextlib.redirect_stdout(output):module.main()\n        assert snapshot['programSHA256']==sha(code.encode()) and same(json.loads(output.getvalue()),snapshot['result'])")
a=s.index("'checks':CHECKS[topic]+");b=s.index("\n            'files':",a)
s=s[:a]+"'checks':CHECKS[topic]+["+repr(dict(en='Four computed SVG variants per topic;12 numeric/geometry tests and36 responsive cases passed. Twelve final Chinese-mobile/English-desktop screenshots all directly inspected after revisions. Full article acceptance recorded separately.',zh='每题四张计算SVG，12数值/几何与36响应式组合通过；修订后12张最终中文手机/英文桌面图全部直接查看，完整文章页面另行验收。'))+"],"+s[b:]
s=s.replace("'render-context-attention-examples.py','render-pretraining", "'render-context-attention-examples.py','render-training-data-examples.py','render-pretraining")
write('scripts/publish-context-attention-013b.py',s)
s=(R/'scripts/validate-training-data-stage.py').read_text()
for a,b in [('013a','013b'),('publish-training-data','publish-context-attention'),('test_training_data_figures','test_context_attention_figures'),('test_training_data_figure_bindings','test_context_attention_figure_bindings'),('render-training-data-examples','render-context-attention-examples'),('==47','==84'),("'formalTests':47","'formalTests':84"),(';47 tests',';84 tests')]:s=s.replace(a,b)
s=s.replace("'render-context-attention-examples.py','render-pretraining", "'render-context-attention-examples.py','render-training-data-examples.py','render-pretraining")
write('scripts/validate-context-attention-stage.py',s)
print('Six formal suites plus twelve figure checks;84 expected, engineering kind preserved; actual main() stdout captured.')
