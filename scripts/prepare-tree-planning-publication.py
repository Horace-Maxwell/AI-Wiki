"""Create production-only 015e tests and guarded publisher; one-shot, no publish."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
'mcts':('UCT allocation and final recommendation are separated; current-player signs, terminal outcomes, visit budgets and rollout limits checked against an independent modulo oracle. All288 cases retained, including finite-search failures and nonmonotonic seeds. No iid-return or universal finite-budget guarantee.', '区分UCT分配与最终推荐；核当前玩家符号、终局结果、访问预算和rollout边界，用独立模3最优解评价全部288场景，保留有限搜索失败与非单调种子，不作iid回报或普遍有限预算保证。'),
'alphazero':('Known-rule PUCT, legal masking, root noise, temperature targets and current-player returns checked. All259 parameter derivatives and eight complete self-play runs checked; separate real moves and480 updates recorded. Tiny no-draw game, fixed exploration coefficient and ordinary-parameter derivative checks do not reproduce board-game strength.', '核已知规则PUCT、合法mask、根噪声、温度目标及当前玩家回报；核259参数导数和八完整自博弈种子，分记真实动作与480更新。无平局小任务、固定探索系数及普通参数梯度检查不是棋类棋力复现。'),
'muzero':('Representation, action-conditioned dynamics, reward/policy/value heads and220 parameter derivatives checked. Search cannot access the real environment; terminal-arrival reward and absorbing padding remain distinct. Eight runs retain one suboptimal seed despite coverage and correct gradients. Full-edge normalization, Monte Carlo targets and ordinary BPTT are explicit teaching differences from v2 ancillary pseudocode.', '核表示、动作条件动力学、reward/policy/value头与220参数导数；搜索不访问真实环境，保留到终点reward及吸收padding区别。八种子有一次次优，覆盖与梯度正确不等于最优。完整边归一、MC目标、普通BPTT与v2随文伪代码的教学差异明确。')}

def main():
 settings=json.loads((P/'settings-015e.json').read_text());topics=tuple(settings);out={}
 support='''"""Only actual production MDX; never fall back to prototypes."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\\n(.*?)\\n```',path.read_text(),re.S)[1]+'\\n'
 module=types.ModuleType(topic);exec(compile(code,str(path),'exec'),module.__dict__);return module
def article_output(module):return module.experiment() if hasattr(module,'experiment') else module.train(0)
def figure_default(topic,data):return data['result'] if topic=='mcts' else data['result']['runs'][0]
C,A,M=map(load,('mcts','alphazero','muzero'))
'''
 out['tests/tree_planning_article_support.py']=support
 s=(P/'test-tree-planning-015e.py').read_text();a=s.index('P=Path(');b=s.index('RESULTS={}',a)
 s=s[:a]+'from tree_planning_article_support import C,A,M\n'+s[b:]
 s=s[:s.index("if __name__=='__main__':")]+'''def tearDownModule():
 import tempfile
 output=Path(os.environ['AIWIKI_015E_SEED_REPORT']) if 'AIWIKI_015E_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015e-seeds-'))/'results.json'
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\\n')
if __name__=='__main__':unittest.main()
'''
 out['tests/test_tree_planning_math_ml_articles.py']=s
 template=(R/'tests/test_model_based_rl_ml_articles.py').read_text().replace('model_planning_article_support','tree_planning_article_support')
 for t,sp in settings.items():
  n=len((P/'program-templates-015e'/f'{t}.py').read_text().splitlines())
  s=re.sub(r"TOPIC='model-based-rl';FORMULAS=7;CODE_LINES=113;name='M'",f"TOPIC={t!r};FORMULAS={sp['formulas']};CODE_LINES={n};name={sp['module']!r}",template,count=1);assert s!=template
  out[f'tests/test_{t.replace("-","_")}_ml_articles.py']=s
 out['tests/test_tree_planning_figure_bindings_ml_articles.py']='''"""Production-only tree planning SVG bindings."""
class ProductionTreePlanningFigures(__import__('test_tree_planning_figures').TreePlanningFigures):
 production=True
'''
 s=(R/'scripts/publish-model-planning-015d.py').read_text().replace('015d','015e').replace('model-planning','tree-planning').replace('model_planning','tree_planning').replace('both teaching programs','all three teaching programs')
 s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M)
 a=s.index('METHODS=');b=s.index('\ndef sha',a)
 methods={t:'Single AI author. Scoped reading: '+' '.join(x['note']['en'] for x in sp['sources'])+f" {sp['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,sp in settings.items()}
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics})+"\nSOURCE_LOCATORS={}\ndef demo_output(module):return module.experiment() if hasattr(module,'experiment') else module.train(0)\ndef figure_default(topic,data):return data['result'] if topic=='mcts' else data['result']['runs'][0]\n"+s[b:]
 for a,b in [("evidence['totalChecks']==30","evidence['totalChecks']==35"),("len(browser['results'])==12","len(browser['results'])==18"),("acceptance['formalTests']==42","acceptance['formalTests']==53"),('len(rows)==3 and len(seen)==3','len(rows)==6 and len(seen)==6'),('9 numeric/geometry tests and12 current responsive cases','9 numeric/geometry tests and18 current responsive cases'),('All six selected current captures directly viewed; revised English titles resolve the retained initial clipping failure.','All nine selected current captures directly viewed; separated visit counts and signed values correct the retained initial color-scale failure.'),('9数值/几何与12个当前响应式组合通过；六张当前选定图均直接实看，英文标题修订已解决保留的初次裁切失败','9数值/几何与18个当前响应式组合通过；九张当前选定图均直接实看，访问数与有符号价值分开后修正保留的初次色标错误'),('Registered two topics and three new sources','Registered three topics and six new sources')]:
  assert a in s,a;s=s.replace(a,b)
 out['scripts/publish-tree-planning-015e.py']=s
 s=(R/'scripts/validate-model-planning-stage.py').read_text().replace('015d','015e').replace('015D','015E').replace('model-planning','tree-planning').replace('model_planning','tree_planning').replace('testsRun==42','testsRun==53').replace('formalTests=42','formalTests=53').replace('21 math/training,12 publication and9 figure','26 math/training,18 publication and9 figure').replace('42 formal checks;24 exact candidate files','53 formal checks;33 exact candidate files')
 out['scripts/validate-tree-planning-stage.py']=s
 for path,s in out.items():assert not (R/path).exists(),path;ast.parse(s)
 for path,s in out.items():
  with (R/path).open('x') as f:f.write(s)
 print('Created production-only scope:26 math/training+18 publication+9 figures=53 checks; not published.')
if __name__=='__main__':main()
