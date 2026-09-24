"""Create formal production-only 015c checks and a guarded publisher, once."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
 'ddpg':('Deterministic chain-rule/action derivatives checked by finite differences; replay surrogate distinguished from start-state gradient. Critic/actor/target order, true termination versus collection limits and target interpolation tested. Eight actual low-dimensional two-step runs retained, not deep-network or robot reproduction.','核确定性链式动作梯度与差分、回放代理和起点目标区别、评论家/演员/目标顺序、真终止与截断及软更新；保留八个低维两步训练种子，不冒充深网络/机器人复现。'),
 'td3':('Separate noise/action clips, twin target minimum, Q1 actor and persistent delayed clock tested. Independent versus correlated error counterexample and all eight runs retained. No certified lower bound or meaningful return advantage over DDPG demonstrated in this teaching task.','核噪声/动作两次裁剪、双目标Q最小值、Q1演员和持久延迟时钟；保留独立/相关误差反例及八种子。本教学任务不提供真实下界或有意义的DDPG对比收益优势。'),
 'maximum-entropy-rl':('Finite-action soft Bellman iteration, KL variational identity, log-sum-exp bounds, reward shifts and residual contraction checked, with an independent two-state linear solve. Soft value includes entropy; finite table guarantees do not transfer automatically to neural or continuous-density settings.','核有限动作软Bellman、KL变分恒等式、log-sum-exp界、评分平移与残差压缩，独立二元线性求值交叉检查；软价值含熵，不把有限表格保证套到神经网络或连续密度。'),
 'sac':('Later no-V SAC uses current-policy next actions, twin critics and fixed alpha in the original teaching program. Pathwise gradients, stable tanh/scaling Jacobians, density quadrature, clipping and temperature-direction examples tested. Eight seeds preserve stochastic reward, soft return and deterministic evaluation separately; automatic temperature was not trained.','后续无V版采用当前策略下一动作和双评论家，原创程序固定alpha；核路径梯度、稳定tanh/缩放Jacobian、密度积分、裁剪和独立温度方向例。八种子分开保存随机奖励/软回报/确定性评价，未训练自动温度。')}


def node(path,name):
 text=(R/path).read_text();n=next(x for x in ast.parse(text).body if isinstance(x,(ast.ClassDef,ast.FunctionDef)) and x.name==name)
 return ast.get_source_segment(text,n)


def main():
 settings=json.loads((P/'settings-015c.json').read_text());topics=tuple(settings);outputs={}
 support='''"""Load only production MDX; no prototype/draft fallback."""
from pathlib import Path
import json,re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 path=ROOT/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\\n(.*?)\\n```',path.read_text(),re.S)[1]+'\\n'
 module=types.ModuleType(topic);exec(compile(code,str(path),'exec'),module.__dict__);return module
def article_output(module):
 return [module.solve(a) for a in (0.01,0.1,0.5,1.0)] if module.__name__=='maximum-entropy-rl' else module.train()
def figure_default(topic,data):
 return data['result']['runs'][0]['td3'] if topic=='td3' else data['result']['runs'][0] if topic=='sac' else data['result']
D,T,M,S=[load(t) for t in ('ddpg','td3','maximum-entropy-rl','sac')]
'''
 outputs['tests/continuous_control_article_support.py']=support
 helper='editorial/pending-015/test-continuous-control-015c.py'
 mathhead='''"""Production-only math, boundary and actual training checks; no manuscript fallback."""
from pathlib import Path
import json,math,os,random,tempfile,unittest
from continuous_control_article_support import D,T,M,S
ROOT=Path(__file__).resolve().parents[1]
'''
 mathtext=mathhead+'\n'+node(helper,'fd')+'\n\n'+'\n\n'.join(node(helper,n) for n in ('DeterministicControlTests','MaximumEntropyTests','SACTests','ActualTrainingTests'))
 old="out=Path(os.environ.get('AIWIKI_015C_SEED_REPORT', ROOT/'preflight-015c'/'all-seeds-reviewed.json'))"
 assert old in mathtext
 mathtext=mathtext.replace(old,"out=Path(os.environ['AIWIKI_015C_SEED_REPORT']) if 'AIWIKI_015C_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015c-seeds-'))/'results.json'")
 outputs['tests/test_continuous_control_math_ml_articles.py']=mathtext+"\n\nif __name__=='__main__':unittest.main()\n"
 base=(R/'tests/test_policy_gradients_ml_articles.py').read_text().split('class PolicyGradientTests')[0]
 base=base[:base.index('import copy,itertools')]
 pub=node('tests/test_policy_gradients_ml_articles.py','PublicationChecks')
 pub=pub.replace("equivalent(self,data['result'],article_output(m))","equivalent(self,figure_default(TOPIC,data),article_output(m))")
 for topic,s in settings.items():
  lines=len((P/'program-templates-015c'/f'{topic}.py').read_text().splitlines())
  head,n=re.subn(r"TOPIC='policy-gradients';FORMULAS=6;CODE_LINES=63;name='pg'",f"TOPIC={topic!r};FORMULAS={s['formulas']};CODE_LINES={lines};name={s['module']!r}",base);assert n==1
  head+='\nfrom continuous_control_article_support import article_output,figure_default\n'
  outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=head+'\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
 outputs['tests/test_continuous_control_figure_bindings_ml_articles.py']='''"""Production continuous-control SVG checks, with no draft fallback."""
class ProductionContinuousControlFigures(__import__('test_continuous_control_figures').ContinuousControlFigures):
 production=True
'''
 # The reused registration machinery is reviewed; all group-specific guards replaced explicitly.
 source=(R/'scripts/publish-policy-optimization-015b.py').read_text().replace('015b','015c').replace('policy-optimization','continuous-control').replace('policy_optimization','continuous_control')
 source=source.replace('creates six immutable payloads per topic','creates six immutable payloads per topic')
 source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
 start,end=source.index('METHODS='),source.index('\ndef sha')
 methods={t:'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
 snippet='METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics})+'\nSOURCE_LOCATORS={}\n'
 snippet+='''\ndef demo_output(module):
 return [module.solve(a) for a in (0.01,0.1,0.5,1.0)] if module.__name__=='maximum-entropy-rl' else module.train()
def figure_default(topic,data):
 return data['result']['runs'][0]['td3'] if topic=='td3' else data['result']['runs'][0] if topic=='sac' else data['result']
'''
 source=source[:start]+snippet+source[end:]
 replacements=[("evidence['status']=='passed' and evidence['totalTests']==75","evidence['status']=='integrated-checkpoint-passed' and evidence['totalChecks']==36"),
  ("len(browser['results'])==36","len(browser['results'])==24"),("acceptance['formalTests']==111","acceptance['formalTests']==60"),
  ("same(demo_output(module),snapshot['result'])","same(demo_output(module),figure_default(topic,snapshot))"),
  ("encoded(snapshot['result'])","encoded(demo_output(module))"),
  ('16 numeric/geometry tests and36 current responsive cases','10 numeric/geometry tests and24 current responsive cases'),
  ('All twelve selected current captures directly viewed. Three groups retain initial captures; three use their actually viewed revised captures.','All eight selected current captures directly viewed; all four groups use the checked initial captures.'),
  ('16数值/几何与36个当前响应式组合通过；十二张当前选定图均直接实看；三组保留初次捕获，三组使用实际看过的修订捕获','10数值/几何与24个当前响应式组合通过；八张当前选定图均直接实看，四组使用已检查的初次捕获'),
  ('Registered six topics and nine new sources','Registered four topics and nine new sources')]
 for a,b in replacements:assert a in source,a;source=source.replace(a,b)
 # A separate production-only numerical suite avoids duplicating shared DDPG/TD3 tests.
 needle="    shutil.copyfile(ROOT/'tests/continuous_control_article_support.py',stage/'tests/continuous_control_article_support.py')"
 assert needle in source
 source=source.replace(needle,needle+"\n    shutil.copyfile(ROOT/'tests/test_continuous_control_math_ml_articles.py',stage/'tests/test_continuous_control_math_ml_articles.py')\n    for name in ['checkpoint-015c-drafts.json','manuscripts-015c-initial/all-seeds.json']+[f'program-templates-015c/{t}.py' for t in TOPICS]:\n        out=stage/'editorial/pending-015'/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(PENDING/name,out)")
 # The earlier standalone math probe is not this group's script; numerical suite covers the current programs.
 source=source.replace(",'check-continuous-control-manuscript-math.py'",'')
 outputs['scripts/publish-continuous-control-015c.py']=source
 for path,text in outputs.items():assert not (R/path).exists(),path;ast.parse(text)
 for path,text in outputs.items():
  with (R/path).open('x') as f:f.write(text)
 print('Formal scope:26 numerical +24 publication +10 figure =60 checks; no publication yet.')

if __name__=='__main__':main()
