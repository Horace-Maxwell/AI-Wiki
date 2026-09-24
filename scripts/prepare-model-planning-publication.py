"""Create 015d production-only tests and guarded publisher once; no publishing here."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
'model-based-rl':('Finite empirical counts, Bellman residual bound, fixed-policy L1 perturbation bound and uncovered-action counterexample checked. Independent 2x2 solves evaluate all four policies; all24 generative-query settings retained. Exact real model is evaluation-only after planning. No MBPO benchmark reproduction or uniform finite-sample guarantee.', '核经验计数、Bellman残差、固定策略L1误差界及未覆盖动作反例；独立二元线性解核四策略，保留24生成式查询设置。真实模型只作规划后的教学评价，不冒称MBPO复现或普遍样本量保证。'),
'dyna':('Real/model Q updates, explicit terminal mask, nonterminal truncation, last-observation model, hierarchical sampling and independent RNG streams checked. Independent BFS verifies shortest path10; all24 training settings retained with separate real/model budgets. First reward discovery unchanged; no full Dyna-Q+ or changing-maze training reproduction.', '核真实/模拟Q更新、终止掩码、非终止截断、最后观测模型、两级抽样与独立随机流；独立BFS核最短10步，保留24训练设置和两种预算。首次奖励发现不变，未实现全Dyna-Q+或变化迷宫训练复现。')}

def main():
 settings=json.loads((P/'settings-015d.json').read_text());topics=tuple(settings);out={}
 support='''"""Production MDX only; no draft or prototype fallback."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\\n(.*?)\\n```',path.read_text(),re.S)[1]+'\\n'
 module=types.ModuleType(topic);exec(compile(code,str(path),'exec'),module.__dict__);return module
def article_output(module):return module.experiment()
def figure_default(topic,data):return data['result']
M,D=map(load,('model-based-rl','dyna'))
'''
 out['tests/model_planning_article_support.py']=support
 mathtext=(P/'test-model-planning-015d.py').read_text()
 start=mathtext.index('ROOT =');end=mathtext.index('\nclass ModelTests',start)
 mathtext=mathtext[:start]+'from model_planning_article_support import M,D\n'+mathtext[end:]
 mathtext=mathtext[:mathtext.index("if __name__=='__main__':")]+'''def tearDownModule():
    import tempfile
    output=Path(os.environ['AIWIKI_015D_SEED_REPORT']) if 'AIWIKI_015D_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015d-seeds-'))/'results.json'
    with output.open('x') as f: json.dump(RESULTS,f,indent=2); f.write('\\n')
if __name__=='__main__': unittest.main()
'''
 out['tests/test_model_planning_math_ml_articles.py']=mathtext
 template=(R/'tests/test_ddpg_ml_articles.py').read_text().replace('continuous_control_article_support','model_planning_article_support')
 for topic,s in settings.items():
  n=len((P/'program-templates-015d'/f'{topic}.py').read_text().splitlines())
  text=re.sub(r"TOPIC='ddpg';FORMULAS=6;CODE_LINES=100;name='d'",f"TOPIC={topic!r};FORMULAS={s['formulas']};CODE_LINES={n};name={s['module']!r}",template,count=1)
  assert text!=template
  out[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=text
 out['tests/test_model_planning_figure_bindings_ml_articles.py']='''"""Production-only model-planning SVG bindings."""
class ProductionModelPlanningFigures(__import__('test_model_planning_figures').ModelPlanningFigures):
 production=True
'''
 pub=(R/'scripts/publish-continuous-control-015c.py').read_text().replace('015c','015d').replace('continuous-control','model-planning').replace('continuous_control','model_planning').replace('all four teaching programs','both teaching programs')
 pub=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),pub,count=1,flags=re.M)
 start=pub.index('METHODS=');end=pub.index('\ndef sha',start)
 methods={t:'Single AI author. Scoped reading: '+' '.join(x['note']['en'] for x in s['sources'])+f" {s['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,s in settings.items()}
 pub=pub[:start]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics})+"\nSOURCE_LOCATORS={}\ndef demo_output(module):return module.experiment()\ndef figure_default(topic,data):return data['result']\n"+pub[end:]
 replacements=[("evidence['totalChecks']==36","evidence['totalChecks']==30"),("len(browser['results'])==24","len(browser['results'])==12"),("acceptance['formalTests']==60","acceptance['formalTests']==42"),('len(rows)==9 and len(seen)==9','len(rows)==3 and len(seen)==3'),('10 numeric/geometry tests and24 current responsive cases','9 numeric/geometry tests and12 current responsive cases'),('All eight selected current captures directly viewed; all four groups use the checked initial captures.','All six selected current captures directly viewed; revised English titles resolve the retained initial clipping failure.'),('10数值/几何与24个当前响应式组合通过；八张当前选定图均直接实看，四组使用已检查的初次捕获','9数值/几何与12个当前响应式组合通过；六张当前选定图均直接实看，英文标题修订已解决保留的初次裁切失败'),('Registered four topics and nine new sources','Registered two topics and three new sources')]
 for a,b in replacements:assert a in pub,a;pub=pub.replace(a,b)
 pub=pub.replace('if isinstance(a,list):return','if isinstance(a,(list,tuple)):return')
 out['scripts/publish-model-planning-015d.py']=pub
 stage=(R/'scripts/validate-continuous-control-stage.py').read_text().replace('015c','015d').replace('015C','015D').replace('continuous-control','model-planning').replace('continuous_control','model_planning').replace('testsRun==60','testsRun==42').replace('formalTests=60','formalTests=42').replace('26 math/training,24 publication and10 figure','21 math/training,12 publication and9 figure').replace('60 formal checks;42 exact candidate files','42 formal checks;24 exact candidate files')
 out['scripts/validate-model-planning-stage.py']=stage
 for path,text in out.items():assert not (R/path).exists(),path;ast.parse(text)
 for path,text in out.items():
  with (R/path).open('x') as f:f.write(text)
 print('Formal scope:21 numerical +12 publication +9 figure =42 checks. Not published.')
if __name__=='__main__':main()
