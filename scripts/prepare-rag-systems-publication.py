"""Prepare self-contained 014b formal suites and a one-use staged publisher."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
DETAILS={
 'vector-databases':('Executed persistence, snapshot, upsert/delete, eligibility, SQL parameter data and incompatible-space rejection. Tenant filter is not authentication; no ANN or distributed claim.','执行持久化、备份、更新/删除、合格过滤、SQL参数及不兼容空间拒绝；租户过滤不冒称认证，无ANN或分布式声称。'),
 'chunking':('Checked original character spans, full and budgeted containment, overlap storage, duplicates, parent recovery and whitespace-token limits.','核原文字符范围、全量和预算内包含、重叠存储、重复、父级恢复与空白词限制。'),
 'query-expansion':('Checked hand cosine, exact synthetic drift, zero-weight identity, pseudo-feedback normalization and unknown vocabulary. No HyDE model run.','核手算余弦、合成漂移、零权恒等、伪反馈归一及未知词；未运行HyDE模型。'),
 'rag':('Trained a finite document-conditioned generator; checked finite-difference gradient, normalization, one-token equivalence, hand marginalization and swapped retrieval priors. No text encoder, autoregression or retriever training.','真实训练有限文档条件生成器；核有限差分、归一、单词元等价、手算边际化和交换检索先验；无文本编码、自回归或检索器训练。'),
 'rag-evaluation':('Checked finite independent truth/support labels, stale and unsupported answers, wrong citations, abstention and Wilson endpoints. The interval is not applied to designed cases. No LLM judge or PPI reproduction.','核独立有限事实/支持标签、过期与无据答案、错引、拒答及Wilson端点；不把区间套到设计案例，未复现LLM裁判或PPI。'),
 'graph-rag':('Enumerated all203 six-node partitions; checked modularity17/38, relabel invariance, local/global sources and preserved bridge. Authored graph, no Leiden or LLM extraction.','穷举六节点203分区；核模块度17/38、标签置换不变、局部/全局来源及桥保全；原创图，无Leiden或LLM抽取。'),
 'retrieval-feedback':('Checked Rocchio by hand, held-out query drift, fixed-background EM monotonicity, one-step responsibilities and zero-count/zero-noise limit. Preserved the reproduced NaN failure and repair.','核手算Rocchio、留出查询漂移、固定背景EM单调、单步责任和零计数/零噪声极限；保全NaN复现与修复。')}
def main():
 settings=json.loads((P/'settings-014b.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]+'\nimport tempfile\n'
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'").replace('m.demo()','json.loads(json.dumps(m.demo(),allow_nan=False))')
 count=12
 for t,d in settings.items():
  lines=len((P/f"preflight-014b/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-014').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-014/preflight-014b/test_rag_systems.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo)
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==104,count
 write('tests/test_rag_system_figure_bindings_ml_articles.py','"""Production-MDX RAG-system figures and geometry."""\nclass ProductionRAGSystemFigureChecks(__import__(\'test_rag_system_figures\').RAGSystemFigureChecks):\n    production=True\n')
 loc='Additional IIR2009 reading: physical219 equation9.3 and clipping,221 centroid assumptions,223 separate-collection evaluation,224 pseudo/implicit feedback,226 and227 text below figure global vocabulary expansion. Existing Source preserved.'
 methods={t:'Single AI author. Recorded source scopes (some exact source objects reused from earlier checks): '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0]+(' '+loc if t in ['query-expansion','retrieval-feedback'] else '') for t,d in settings.items()}
 checks={t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics};locators={t:{'iir-online-april-2009':loc} for t in ['query-expansion','retrieval-feedback']}
 s=(R/'scripts/publish-vector-index-014a.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:];s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M)
 replacements=[('014a','014b'),('vector-index','rag-systems'),('vector_index','rag_system'),('==53','==90'),('==61','==104'),('==24','==42'),("len(rows)==5 and len(seen)==6 and reused=={'sbert-first-2019'}","len(rows)==8 and len(seen)==11 and reused=={'iir-online-april-2009','dpr-first-2020','faiss-gpu-first-2017'}"),('four topics and five new sources; one existing source reused','seven topics and eight new sources; three existing sources reused'),('all five teaching programs','all seven teaching programs'),('9 numeric/geometry tests and24 responsive cases','12 numeric/geometry tests and42 responsive cases'),('Eight selected final captures','Fourteen selected final captures'),('9数值/几何与24响应式组合','12数值/几何与42响应式组合'),('实看8张最终图','实看14张最终图')]
 for a,b in replacements:s=s.replace(a,b)
 s=s.replace("'render-rag-systems-examples.py','render-finetuning-examples.py'","'render-rag-systems-examples.py','render-vector-index-examples.py','render-finetuning-examples.py'")
 write('scripts/publish-rag-systems-014b.py',s)
 s=(R/'scripts/validate-vector-index-stage.py').read_text()
 for a,b in [('014a','014b'),('vector-index','rag-systems'),('vector_index','rag_system'),('==61','==104'),("'formalTests':61","'formalTests':104"),(';61 tests',';104 tests'),('corrected-','initial-')]:s=s.replace(a,b)
 s=s.replace("'render-rag-systems-examples.py','render-finetuning-examples.py'","'render-rag-systems-examples.py','render-vector-index-examples.py','render-finetuning-examples.py'")
 write('scripts/validate-rag-systems-stage.py',s)
 print('104 expected formal checks, eight new sources plus three exact reuse; stage before apply.')
if __name__=='__main__':main()
