"""Prepare self-contained 014c formal suites and an exact staged publisher."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
DETAILS={
'recommendation-systems':('Checked temporal availability, eligibility, candidate ceiling, counts 2 versus leaky14, cold-user fallback and three rule-based lists. Authored labels, no trained ranker or online gain.','核时间可用性、资格、候选上限、2次与泄漏14次、冷用户回退和三份规则列表；设定标签，无训练排序器或线上收益。'),
'collaborative-filtering':('Checked co-rated adjusted cosine by an independent scalar loop, support shrinkage, positive weights, convex prediction, missing versus zero, constant denominators and fallback. Disclosed neighborhood variant.','用独立标量循环核共同评分调整余弦；核支持收缩、正权、凸组合、缺失与零、常数分母和回退；明示邻域变体。'),
'matrix-factorization-recsys':('Checked exact biased ALS blocks, normal equations, global-once penalty, monotonic objective, empty rows/columns and rotation invariance;164/88 synthetic split, fixed hyperparameters.','核带偏置ALS精确分块、正规方程、全局一次惩罚、单调目标、空行列与旋转不变；164/88合成划分，超参数固定。'),
'implicit-feedback':('Checked all-pair confidence ALS against independently constructed dense equations, unobserved loss5.2, confidence hand values1/2 and5/6, cold user and consumed-item exclusion. No click-probability claim.','全对置信ALS与独立稠密方程比对；核未观察损失5.2、置信手算1/2及5/6、冷用户和已消费排除；不称点击概率。'),
'content-based-recommendation':('Checked ridge profile, unpenalized intercept, exact feature contributions, hand solution, identical metadata ties, negative score and zero features. No held-out quality or causal interpretation.','核岭画像、不惩罚截距、精确特征贡献、手算、同属性并列、负分与零特征；无留出质量或因果解释声称。'),
'factorization-machines':('Checked degree-two identity by explicit pair loops, every parameter by finite differences, zero-factor stagnation, two-hot MF equivalence and actual batch training;32/8 FM-generated synthetic split.','用显式配对核二阶恒等式，逐参数有限差分；核零因子停滞、双独热MF等价及真实整批训练；32/8为FM生成的合成划分。')}
def main():
 settings=json.loads((P/'settings-014c.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'").replace('m.demo()','json.loads(json.dumps(m.demo(),allow_nan=False))')
 count=11
 for t,d in settings.items():
  lines=len((P/f"preflight-014c/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-014').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-014/preflight-014c/test_recommendation.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo)
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==94,count
 write('tests/test_recommendation_figure_bindings_ml_articles.py','"""Production-MDX recommendation figures and geometry."""\nclass ProductionRecommendationFigureChecks(__import__(\'test_recommendation_figures\').RecommendationFigureChecks):\n    production=True\n')
 methods={t:'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
 checks={t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics}
 s=(R/'scripts/publish-rag-systems-014b.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:];s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M)
 replacements=[('014b','014c'),('rag-systems','recommendation'),('rag_system','recommendation'),('==90','==82'),('==104','==94'),('==42','==36'),("len(rows)==8 and len(seen)==11 and reused=={'iir-online-april-2009','dpr-first-2020','faiss-gpu-first-2017'}","len(rows)==7 and len(seen)==7 and not reused"),('seven topics and eight new sources; three existing sources reused','six topics and seven new sources'),('all seven teaching programs','all six teaching programs'),('12 numeric/geometry tests and42 responsive cases','11 numeric/geometry tests and36 responsive cases'),('Fourteen selected final captures directly viewed','Twelve selected captures visually checked;11 current images match previously viewed bytes and the revised matrix-factorization image was viewed again'),('12数值/几何与42响应式组合','11数值/几何与36响应式组合'),('实看14张最终图','12张选定图已实看，其中11张当前图与已看图字节相同，修订后的矩阵分解图已重看'),('2026-09-20','2026-09-23')]
 for a,b in replacements:s=s.replace(a,b)
 write('scripts/publish-recommendation-014c.py',s)
 s=(R/'scripts/validate-rag-systems-stage.py').read_text()
 for a,b in [('014b','014c'),('rag-systems','recommendation'),('rag_system','recommendation'),('==104','==94'),("'formalTests':104","'formalTests':94"),(';104 tests',';94 tests'),('2026-09-20','2026-09-23')]:s=s.replace(a,b)
 write('scripts/validate-recommendation-stage.py',s)
 print('94 expected formal checks; seven new sources; stage before apply.')
if __name__=='__main__':main()
