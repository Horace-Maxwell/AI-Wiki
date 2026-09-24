"""Create one-shot 015f production tests and guarded publisher; no publishing."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={'world-models':('Observation-conditioned inference and observation-free prediction separated; KL direction, beta1 ELBO conditions and finite lambda bootstrap checked independently. Actual PCA/least-squares world model and CEM controller evaluated on all8seeds, with13 control/program checks plus3 probabilistic derivations. Independent one-step control oracle and closed-form trajectories; no real environment in imagination.1D optimism changes sign;2D exactness is designed into the linear task. No VAE/RSSM/Dreamer benchmark reproduction.', '区分带观察推断与无未来观察的预测；独立核KL方向、beta1的ELBO条件与有限lambda自举。真实PCA/最小二乘模型+CEM控制器保留全部8种子，13程序/控制加3概率推导检查。独立单步最优控制与闭式轨迹，真实环境不进想象；1D乐观性变号，2D精确性来自线性任务构造，不冒称VAE/RSSM/Dreamer基准复现。')}
COMPACT="""def compact(result):
 return {**result,'variants':[{k:v for k,v in row.items() if k not in ('real_returns','dream_returns')} for row in result['variants']]}
"""
def main():
 settings=json.loads((P/'settings-015f.json').read_text());out={}
 support='''"""Production MDX only; never fall back to prototypes."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\\n(.*?)\\n```',path.read_text(),re.S)[1]+'\\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
'''+COMPACT+'''def article_output(module):return compact(module.experiment())
def figure_default(topic,data):return compact(data['result']['runs'][0])
W=load('world-models')
'''
 out['tests/world_models_article_support.py']=support
 s=(P/'test-world-models-015f.py').read_text();a=s.index('P=Path(');b=s.index('RESULTS={}',a);s=s[:a]+'from world_models_article_support import W as w\nimport math\n'+s[b:];s=s[:s.index("if __name__=='__main__':")]
 probe=(P/'research-probes-015f.py').read_text();probe=probe[probe.index('class DerivationTests'):probe.index("if __name__=='__main__':")].replace('RESULTS','DERIVATIONS')
 s+='\nDERIVATIONS={}\n'+probe+'''\ndef tearDownModule():
 import tempfile
 output=Path(os.environ['AIWIKI_015F_SEED_REPORT']) if 'AIWIKI_015F_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015f-seeds-'))/'results.json'
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\\n')
if __name__=='__main__':unittest.main()
'''
 out['tests/test_world_models_math_ml_articles.py']=s
 s=(R/'tests/test_mcts_ml_articles.py').read_text().replace('tree_planning_article_support','world_models_article_support')
 n=len((P/'program-templates-015f/world-models.py').read_text().splitlines());s=s.replace("TOPIC='mcts';FORMULAS=6;CODE_LINES=103;name='C'",f"TOPIC='world-models';FORMULAS=8;CODE_LINES={n};name='W'")
 out['tests/test_world_models_ml_articles.py']=s
 out['tests/test_world_models_figure_bindings_ml_articles.py']='''"""Production-only world-model figure bindings."""
class ProductionWorldModelsFigures(__import__('test_world_models_figures').WorldModelsFigures):
 production=True
'''
 s=(R/'scripts/publish-tree-planning-015e.py').read_text().replace('015e','015f').replace('tree-planning','world-models').replace('tree_planning','world_models').replace('all three teaching programs are original','the teaching program is original')
 s=re.sub(r'^TOPICS=.*$',"TOPICS=('world-models',)",s,count=1,flags=re.M);a=s.index('METHODS=');b=s.index('\ndef sha',a)
 methods={t:'Single AI author. Scoped reading: '+' '.join(x['note']['en'] for x in sp['sources'])+' Eight paired equations and four explained exercises. '+DETAILS[t][0] for t,sp in settings.items()}
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in settings})+'\nSOURCE_LOCATORS={}\n'+COMPACT+"def demo_output(module):return compact(module.experiment())\ndef figure_default(topic,data):return compact(data['result']['runs'][0])\n"+s[b:]
 for a,b in [("evidence['totalChecks']==35","evidence['totalChecks']==24"),("len(browser['results'])==18","len(browser['results'])==6"),("acceptance['formalTests']==53","acceptance['formalTests']==30"),('len(rows)==6 and len(seen)==6','len(rows)==3 and len(seen)==3'),('9 numeric/geometry tests and18 current responsive cases','8 numeric/geometry tests and6 current responsive cases'),('All nine selected current captures directly viewed; separated visit counts and signed values correct the retained initial color-scale failure.','All three selected current captures directly viewed. Two initial English spacing edits preserved; numeric results unchanged.'),('9数值/几何与18个当前响应式组合通过；九张当前选定图均直接实看，访问数与有符号价值分开后修正保留的初次色标错误','8数值/几何与6个当前响应式组合通过；三张当前选定图均直接实看，初次两处英文间距修订保留，数值不变'),('Registered three topics and six new sources','Registered one topic and three new sources')]:assert a in s,a;s=s.replace(a,b)
 out['scripts/publish-world-models-015f.py']=s
 s=(R/'scripts/validate-tree-planning-stage.py').read_text().replace('015e','015f').replace('015E','015F').replace('tree-planning','world-models').replace('tree_planning','world_models').replace('testsRun==53','testsRun==30').replace('formalTests=53','formalTests=30').replace('26 math/training,18 publication and9 figure','16 math/training/derivations,6 publication and8 figure').replace('53 formal checks;33 exact candidate files','30 formal checks;15 exact candidate files')
 out['scripts/validate-world-models-stage.py']=s
 for p,s in out.items():assert not (R/p).exists(),p;ast.parse(s)
 for p,s in out.items():
  with (R/p).open('x') as f:f.write(s)
 print('Prepared16 math/control/derivations+6 publication+8 figures=30checks; not published.')
if __name__=='__main__':main()
