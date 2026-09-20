"""Prepare six source-bound reasoning candidates without publishing or overwriting prior work."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(name,s):
 with (R/name).open('x') as f:f.write(s)
def node(name,symbol):
 s=(R/name).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==symbol);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-013f.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
 helper=node('editorial/pending-013/preflight-013f/test_prototypes.py','finite_gradient');aliases=dict(zip(topics,['ch','sc','ts','bu','pr','ve']));count=11
 for t,d in settings.items():
  lines=len((P/f"preflight-013f/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS=7;CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-013')
  algorithm=node('editorial/pending-013/preflight-013f/test_prototypes.py',d['testClass']);algorithm=re.sub(r'\b'+aliases[t]+r'\.', 'm.',algorithm)
  s=h+helper+'\n\n'+algorithm+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
  write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==89,count
 write('tests/test_reasoning_figure_bindings_ml_articles.py','''"""Eleven independent reasoning/geometry checks execute production MDX."""
class ProductionReasoningFigureChecks(__import__('test_reasoning_figures').ReasoningFigureChecks):
    production=True
''')
 details={
 'chain-of-thought':('Authored joint probabilities, greedy versus joint MAP versus answer marginal, and correct-final/valid-step distinction verified. No claim that generated words expose all internal computation.','核原创联合概率、贪心与联合MAP及答案边缘差异，分清答案正确与步骤有效；不声称生成文字揭示全部内部计算。'),
 'self-consistency':('Exact multinomial enumeration checked against all ordered five-draw sequences, first-encounter tie convention, correlated-shock limit and seeded simulation. Wrong-mode amplification and numeric answer normalization explicit.','多项精确枚举与五次抽样全部有序结果对照；首次出现平票、相关冲击极限和固定种子模拟核验，明示错误众数与数值答案归一。'),
 'tree-of-thoughts':('Exact Fraction search, card conservation, zero division, beam losses, DFS solution and frontier bounds checked. Generated-successor counts differ from unique DFS visits; no LM experiment.','核精确分数搜索、用牌守恒、零除、窄束失败、DFS解及前沿界；生成后继数与DFS独特访问数不同，未运行语言模型。'),
 'test-time-compute':('Budget dynamic programming verified by exhaustive allocations under known probabilities and a perfect selector. Probing costs, reversed estimates and damaging revisions retained; not a measured LLM scaling law.','已知概率和完美选择器条件下，预算动态规划与穷举核对；计入探测、误估与有害修订，不冒充语言模型实测缩放律。'),
 'process-supervision':('First-error labels retained, later steps censored; exact 72/144/108 counts, gradients and stationarity checked. Arithmetic residuals are oracle features, not learned reasoning; product scores not automatically calibrated.','首错有标签、后续截断；核72解144步108保留及梯度和驻点。算术残差是真值特征而非学会推理；乘积分数不自动校准。'),
 'verifiable-rewards':('Bounded non-executing AST interpreter checks exact value and card multiset. Weak shortcuts, all-logit gradients, finite-step oracle gaps and zero group variance checked. Finite policy example does not implement GRPO/PPO.','有界且不执行候选代码的AST解释器核精确值及牌多重集；弱检验捷径、全梯度、有限步差距和组零方差均核；有限策略例子不是GRPO/PPO实现。')}
 methods={t:'Single AI author. '+' '.join(x['note']['en'] for x in d['sources'])+' Seven paired equations and four explained exercises. '+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-alignment-013e.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:]
 s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
 for a,b in [('013e','013f'),('==65','==77'),('==75','==89'),('==30','==36'),('all five teaching','all six teaching'),('test_alignment_figures','test_reasoning_figures'),('test_alignment_figure_bindings','test_reasoning_figure_bindings'),('Registered five topics','Registered six topics'),('10 numeric/geometry tests and30 responsive cases','11 numeric/geometry tests and36 responsive cases'),('Ten selected final captures','Twelve selected final captures'),('10数值/几何与30响应式组合','11数值/几何与36响应式组合'),('实看10张最终图','实看12张最终图'),('render-alignment-examples','render-reasoning-examples')]:s=s.replace(a,b)
 write('scripts/publish-reasoning-013f.py',s)
 s=(R/'scripts/validate-alignment-stage.py').read_text()
 for a,b in [('013e','013f'),('publish-alignment','publish-reasoning'),('test_alignment_figures','test_reasoning_figures'),('test_alignment_figure_bindings','test_reasoning_figure_bindings'),('==75','==89'),("'formalTests':75","'formalTests':89"),(';75 tests',';89 tests'),('render-alignment-examples','render-reasoning-examples')]:s=s.replace(a,b)
 write('scripts/validate-reasoning-stage.py',s)
 print('Six formal suites plus eleven figure checks prepared;89 expected.')
if __name__=='__main__':main()
