"""Prepare 013j original algorithm suites and publication tools once; no production writes."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-013j.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'").replace('m.demo()','json.loads(json.dumps(m.demo(),allow_nan=False))')
 count=10
 for t,d in settings.items():
  lines=len((P/f"preflight-013j/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-013').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-013/preflight-013j/test_neural_retrieval.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo)
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==75,count
 write('tests/test_neural_retrieval_figure_bindings_ml_articles.py','"""Production-MDX neural retrieval figure binding and geometry checks."""\nclass ProductionNeuralRetrievalFigureChecks(__import__(\'test_neural_retrieval_figures\').NeuralRetrievalFigureChecks):\n    production=True\n')
 details={
 'dense-retrieval':('Checked exact/approximate neighbors versus judged relevance, zero/extreme vectors, rotation and stale-cache rejection; counts are conceptual, not runtime.','核精确/近似邻居与相关性区别、零及极端向量、旋转与缓存版本拒绝；计数非实测运行成本。'),
 'bi-encoders':('Finite differences verify both encoder gradients; checked multi-positive set probability, false negatives, score shifts, empty/OOV and document caching. Training fixture only.','有限差分核两编码器梯度；核多正例集合概率、假负例、评分平移、空/OOV及文档缓存，仅训练小数据。'),
 'sparse-neural-retrieval':('Finite differences verify sum/max pooling and regularized ranking gradients; checked expansion, repeated tokens, empty input, active products and surrogate counterexample.','有限差分核sum/max池化与正则排名梯度；核扩展、重复词元、空输入、活跃乘积和替代量反例。'),
 'hybrid-search':('Checked one-based RRF, missing/duplicate conventions, scale invariance, normalization, shared errors and candidate depth; authored scores, no learned-model benchmark.','核从1起的RRF、缺失/重复约定、尺度不变性、归一化、共同错误与候选深度；设定评分，不是学习模型基准。'),
 'cross-encoder-reranking':('Finite differences verify both MLP layers and biases; checked order collision, weighted loss stability, candidate ceiling and pair costs. Resubstitution only, not BERT.','有限差分核MLP两层及偏置；核词序碰撞、加权损失稳定性、候选上限及逐对成本；仅训练回代，非BERT。')}
 methods={t:'Single AI author. '+' '.join(x['note']['en'] for x in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-classic-retrieval-013i.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:];s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M)
 for a,b in [('013i','013j'),('classic-retrieval','neural-retrieval'),('classic_retrieval','neural_retrieval'),('len(rows)==7 and len(seen)==7','len(rows)==6 and len(seen)==6'),('seven new sources','six new sources')]:s=s.replace(a,b)
 write('scripts/publish-neural-retrieval-013j.py',s)
 s=(R/'scripts/validate-classic-retrieval-stage.py').read_text()
 for a,b in [('013i','013j'),('classic-retrieval','neural-retrieval'),('classic_retrieval','neural_retrieval')]:s=s.replace(a,b)
 write('scripts/validate-neural-retrieval-stage.py',s)
 print('75 expected formal checks; six new sources; stage before apply.')
if __name__=='__main__':main()
