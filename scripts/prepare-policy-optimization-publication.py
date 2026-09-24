"""Prepare production-only 015b checks and guarded publisher; no publication here."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
'policy-gradients':('Four-trajectory score gradient checked against finite differences and full-return enumeration; outer time discount, gamma0 boundary, baseline cancellation and unnormalized occupancy distinguished. Fixed support and parameter-independent environment assumptions retained; no arbitrary-critic compatibility claim.', '四轨迹得分梯度与有限差分及完整回报枚举对照；核外层时间折扣、gamma0、基线消去和未归一化访问量，保留固定支持/参数无关环境条件，不冒称任意评论家兼容。'),
'reinforce':('Frozen policy and prior-batch baseline; exact expected episodic gradients and Bernoulli baseline-variance counterexample. All eight seeds for both variants retained. Same-state scalar variance optimum is not a whole-trajectory covariance optimum; no demonstrated general training advantage.', '冻结策略与此前批基线，核回合梯度期望和Bernoulli基线方差反例；保留两组各八种子。单状态标量最优基线不冒称整轨迹协方差最优，不主张一般训练优势。'),
'actor-critic':('Exact-value TD advantage identity, action-dependent next-value error and inexact terminal-baseline counterexample checked. Actor score and critic semi-gradient targets are frozen within each episode. Eight seeds and state-value errors retained; no claim to reproduce Konda two-timescale convergence.', '核精确V的TD优势、动作相关下一值误差和错误终止基线反例；回合内冻结演员得分及评论家半梯度目标。保留八种子与状态值误差，不声称复现Konda两时间尺度收敛。'),
'advantage-estimation':('Independent finite residual sums and lambda1 telescoping match reverse GAE. Bootstrap and trace-continuation masks separately test termination, truncation, reset and simultaneous flags; endpoint value retained. Gamma-just, conditional advantage bias and start-discount objective conventions distinguished.', '有限残差和、lambda1望远镜与反向GAE一致；分别核自举/迹掩码、终止、截断、重置及同时结束，保留末值。区分gamma-just、条件优势偏差与起始折扣目标约定。'),
 'trpo':('Shared-feature exact contextual-bandit surrogate and old||new KL; Fisher quadratic checked by finite differences, CG against a known linear system, zero/nonpositive curvature and actual full-step rejection/half-step acceptance. Failed search restores old parameters; mean-KL rare-state counterexample retained. No trajectory benchmark or maximum-state guarantee.', '共享特征精确上下文老虎机、old||new KL；Fisher差分、CG已知解、零/非正曲率、真实全步拒绝/半步接受和失败恢复均检查。保留平均KL稀有状态反例，不作轨迹基准或逐状态保证。'),
 'ppo':('Both advantage-sign branches checked by finite differences away from kinks; frozen old log probabilities/advantages, sampled bandit cycles and all eight seeds retained. One large update overshoots ratio and KL despite stopping; finite-sample approximate KL can be negative. Exact known baseline and no entropy/value loss clearly scoped.', '远离拐点核正负优势分支有限差分，旧log概率/优势冻结，保留真实采样老虎机与八种子。大步越过ratio和KL而早停不回滚；有限样本近似KL可负。明确真实已知基线且无熵/价值损失。')}


def node(path,name):
 text=(R/path).read_text();n=next(x for x in ast.parse(text).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name==name)
 return ast.get_source_segment(text,n)


def main():
 settings=json.loads((P/'settings-015b.json').read_text());topics=tuple(settings);outputs={}
 helper='editorial/pending-015/preflight-015b/test_policy_optimization.py'
 support='''"""Load only real production MDX; never use prototype or draft fallback."""
from pathlib import Path
import contextlib,io,itertools,json,math,re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 p=ROOT/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\\n(.*?)\\n```',p.read_text(),re.S)[1]+'\\n'
 m=types.ModuleType(topic);exec(compile(code,str(p),'exec'),m.__dict__);return m
def article_output(module):
 capture=io.StringIO()
 with contextlib.redirect_stdout(capture):module.main()
 return json.loads(capture.getvalue())
pg,rf,ac,ga,tr,pp=[load(t) for t in ('policy-gradients','reinforce','actor-critic','advantage-estimation','trpo','ppo')]
'''
 support+='\n'+node(helper,'close_vector')+'\n\n'+node(helper,'episodes')+'\n'
 outputs['tests/policy_optimization_article_support.py']=support
 base=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_two_tower_models_ml_articles.py','PublicationChecks').replace('json.loads(json.dumps(m.demo(),allow_nan=False))','article_output(m)')
 count=16
 for topic,s in settings.items():
  lines=len((P/f'program-templates-015b/{topic}.py').read_text().splitlines())
  head,n=re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={s['formulas']};CODE_LINES={lines};name={s['module']!r}",base);assert n==1
  head=head.replace('pending-011','pending-015')+'\nimport random\nfrom policy_optimization_article_support import pg,rf,ac,ga,tr,pp,close_vector,episodes,article_output\n'
  text=head+'\n'+node(helper,s['testClass'])+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
  outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=text
 assert count==111,count
 outputs['tests/test_policy_optimization_figure_bindings_ml_articles.py']='''"""Production policy optimization figures, with no manuscript fallback."""
class ProductionPolicyOptimizationFigures(__import__('test_policy_optimization_figures').PolicyOptimizationFigures):
    production=True
'''
 source=(R/'scripts/publish-dqn-extension-015a.py').read_text()
 replacements=[('015a','015b'),('dqn-extension','policy-optimization'),('dqn_extension','policy_optimization')]
 for old,new in replacements:source=source.replace(old,new)
 start,end=source.index('METHODS='),source.index('\ndef sha')
 methods={t:'Single AI author. Scoped reading: '+' '.join(s['note']['en'] for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
 snippet='METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics})+'\nSOURCE_LOCATORS={}\n'
 snippet+='\ndef demo_output(module):\n    import contextlib,io\n    capture=io.StringIO()\n    with contextlib.redirect_stdout(capture):module.main()\n    return json.loads(capture.getvalue())\n'
 source=source[:start]+snippet+source[end:]
 source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
 changes=[("evidence['totalTests']==72","evidence['totalTests']==75"),("len(browser['results'])==24","len(browser['results'])==36"),
  ("acceptance['formalTests']==80","acceptance['formalTests']==111"),('len(rows)==6 and len(seen)==6 and not reused','len(rows)==9 and len(seen)==9 and not reused'),
  ('Registered four topics and six new sources','Registered six topics and nine new sources'),
  ('json.loads(json.dumps(module.demo(),allow_nan=False))','demo_output(module)'),
  ('14 numeric/geometry tests and24 current responsive cases','16 numeric/geometry tests and36 current responsive cases'),
  ('All eight selected current captures directly viewed. Two unchanged groups retain initial captures, two revised groups use new captures; actual assets and manuscripts are SHA bound.',
   'All twelve selected current captures directly viewed. Three groups retain initial captures; three use their actually viewed revised captures. Actual assets and manuscripts are SHA bound.'),
  ('14数值/几何与24个当前响应式组合通过；八张选定当前截图均实看；两组未变图保留初次捕获，两组改图使用新捕获，实际资产及稿件SHA绑定',
   '16数值/几何与36个当前响应式组合通过；十二张当前选定图均直接实看；三组保留初次捕获，三组使用实际看过的修订捕获，资产与稿件SHA绑定')]
 for old,new in changes:assert old in source,old;source=source.replace(old,new)
 needle="    for path,data in (new|changed).items():"
 assert source.count(needle)==1
 source=source.replace(needle,"    shutil.copyfile(ROOT/'tests/policy_optimization_article_support.py',stage/'tests/policy_optimization_article_support.py')\n"+needle)
 outputs['scripts/publish-policy-optimization-015b.py']=source
 source=(R/'scripts/validate-dqn-extension-stage.py').read_text()
 for old,new in replacements:source=source.replace(old,new)
 source=source.replace('==80','==111').replace("'formalTests':80","'formalTests':111").replace(';80 tests',';111 tests')
 needle=" deps += [R/'scripts'/x for x in"
 assert source.count(needle)==1;source=source.replace(needle," deps += [R/'tests/policy_optimization_article_support.py']\n"+needle)
 outputs['scripts/validate-policy-optimization-stage.py']=source
 for path,text in outputs.items():assert not (R/path).exists(),path;ast.parse(text)
 for path,text in outputs.items():
  with (R/path).open('x') as f:f.write(text)
 print('111 formal production-only checks and guarded publisher prepared; production unchanged.')


if __name__=='__main__':main()
