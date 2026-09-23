"""Prepare self-contained 014d formal suites and an exact staged publisher."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
DETAILS={'two-tower-models': ('Jointly trained two nonlinear towers; checked every weight gradient, independent scalar dot products, stale versus refreshed item cache, eligibility and separate importance-weight expectation. Training accuracy is not held-out quality.', '联合训练非线性双塔，核每个权重梯度、独立标量点积、旧/刷新缓存、资格与独立重要性权重期望；训练准确率不称留出质量。'), 'sequential-recommendation': ('Checked smoothed suffix counts, order0/1/2, hard backoff, session boundaries, time cutoff and unseen context.30 synthetic sessions/66 transitions; not SASRec or FPMC training.', '核平滑后缀计数、零/一/二阶、硬回退、会话边界、时间截止与未见情境；30合成会话/66转移，非SASRec或FPMC训练。'), 'ranking-objectives': ('Checked point/pair/list gradients by finite differences, score-shift invariance, stable extreme logistic loss and hand NDCG. Three authored training lists; gain-target CE is an explicit teaching choice.', '点/对/列表梯度有限差分，核平移不变、极端稳定逻辑损失与手算NDCG；三份设定训练列表，增益目标CE为明示教学选择。'), 'cold-start': ('Checked four disjoint groups, training-only identity indicators, ridge normal equations, held-out-label invariance and missing attributes.27 training/37 test pairs from attribute-cross truth; linear-cross baseline, not LightFM.', '核四个互斥分组、仅训练身份指示、岭正规方程、留出标签不变与缺失属性；27训练/37测试来自属性交叉真值，线性交叉基线非LightFM。'), 'recommendation-diversity': ('Checked MMR by hand, relevance versus redundancy, pair sum/mean normalization, permutation invariance, negative similarities, candidate limits and undefined singleton metric. TIPSTER resolves earlier formula parentheses; no user-study reproduction.', '手算MMR，核相关/冗余、配对和/均值、置换不变、负相似、候选限制和单项未定义指标；TIPSTER核清较早公式括号，不复现用户研究。')}
def main():
 settings=json.loads((P/'settings-014d.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'").replace('m.demo()','json.loads(json.dumps(m.demo(),allow_nan=False))')
 count=10
 for t,d in settings.items():
  lines=len((P/f"preflight-014d/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-014').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-014/preflight-014d/test_recommendation_advanced.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo)
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==81,count
 write('tests/test_recommendation_advanced_figure_bindings_ml_articles.py','"""Production-MDX recommendation figures and geometry."""\nclass ProductionAdvancedRecommendationFigureChecks(__import__(\'test_recommendation_advanced_figures\').AdvancedRecommendationFigureChecks):\n    production=True\n')
 methods={t:'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
 checks={t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics}
 s=(R/'scripts/publish-recommendation-014c.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:];s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M)
 replacements=[('014c','014d'),('render-recommendation-examples','render-recommendation-advanced-examples'),('test_recommendation_figures','test_recommendation_advanced_figures'),('test_recommendation_figure_bindings','test_recommendation_advanced_figure_bindings'),('==82','==71'),('==94','==81'),('==36','==30'),("len(rows)==7 and len(seen)==7 and not reused","len(rows)==7 and len(seen)==10 and reused=={'dpr-first-2020','pazzani-content-2007','burges-ranking-overview-2010'}"),('six topics and seven new sources','five topics and seven new sources; three exact reused sources'),('all six teaching programs','all five teaching programs'),('11 numeric/geometry tests and36 responsive cases','10 numeric/geometry tests and30 responsive cases'),('Twelve selected captures visually checked;11 current images match previously viewed bytes and the revised matrix-factorization image was viewed again','Ten selected final captures directly viewed'),('11数值/几何与36响应式组合','10数值/几何与30响应式组合'),('12张选定图已实看，其中11张当前图与已看图字节相同，修订后的矩阵分解图已重看','实看10张最终选定图')]
 for a,b in replacements:s=s.replace(a,b)
 s=s.replace('SOURCE_LOCATORS={}', "SOURCE_LOCATORS={'ranking-objectives': {'burges-ranking-overview-2010': 'Additional reading2026-09-23: physical PDF1 identity,2–3 RankNet logistic score-difference loss and gradients; viewed PDF3. Existing Source object unchanged; no LambdaMART reproduction.'}}")
 write('scripts/publish-recommendation-advanced-014d.py',s)
 s=(R/'scripts/validate-recommendation-stage.py').read_text()
 for a,b in [('014c','014d'),('publish-recommendation-014d','publish-recommendation-advanced-014d'),('render-recommendation-examples','render-recommendation-advanced-examples'),('test_recommendation_figures','test_recommendation_advanced_figures'),('test_recommendation_figure_bindings','test_recommendation_advanced_figure_bindings'),('==94','==81'),("'formalTests':94","'formalTests':81"),(';94 tests',';81 tests')]:s=s.replace(a,b)
 write('scripts/validate-recommendation-advanced-stage.py',s)
 print('81 expected formal checks; seven new sources plus three exact reuse; stage before apply.')
if __name__=='__main__':main()
