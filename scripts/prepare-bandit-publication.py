"""Prepare 92 formal checks and a guarded publisher for five 014i topics."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
DETAILS={
'exploration-exploitation':('Checked epsilon probabilities including maximizing ties, selected greedy actions during exploration, independent arm streams, forced initialization, gap-count losses, seeded standard errors and a separate deterministic-arm lock. Summable exploration is not itself a failure theorem.','核epsilon同分概率、探索仍选贪心、逐臂随机流、强制初始化、gap计数损失、固定种子标准误及独立固定奖励臂锁定；探索可求和不直接证明失败。'),
'multi-armed-bandits':('Checked bounded selected feedback, exact count/mean updates, unobserved arms, gap-count pseudo-regret, noise decomposition and negative observed shortfall. Round-robin pseudo-regret is constant while realized reward varies; audit memory is distinguished from learner state.','核有界所选反馈、计数/均值更新、未观察臂、gap计数伪遗憾、噪声分解和负观测收益差；轮流分配pseudo固定但奖励变化，区分审计内存和学习器状态。'),
'ucb':('Checked completed-pull clock, forced initialization, exact ties, mean-plus-radius arithmetic, inverse-gap expected bound, unit rescaling and count-derived loss. Within-arm IID and across-arm independence explicit; a fixed-prefix inequality is not treated as an adaptive confidence proof.','核已完成拉取时钟、初始化、同分、均值加半径、倒数gap期望界、单位缩放和计数损失；明确臂内i.i.d./跨臂独立，不把固定前缀不等式冒充自适应置信证明。'),
'thompson-sampling':('Checked positive priors, selected-only binary feedback, posterior moments by exact polynomial integration, parameter versus reward draws, probability matching, seeded control and posterior-mean greedy comparison. Repeated draws do not count as feedback; no universal Bayesian optimality claim.','核正先验、仅选臂二元反馈、多项式精确积分后验矩、参数与奖励抽样、概率匹配、固定种子控制及均值贪心对照；重复抽样不当新反馈，不宣称普遍贝叶斯最优。'),
'contextual-bandits':('Checked disjoint ridge against batch regression and a hand inverse, chosen-only updates, shape domains, contextual versus fixed-action oracles, fixed accepted-count uniform replay, finite-log exhaustion and nonuniform matching bias. Toy alpha is a tuning parameter, not a general confidence guarantee.','核disjoint ridge对照批量回归和手算逆矩阵、仅选臂更新、形状定义域、情境与固定动作参照、固定接受数均匀回放、有限流耗尽及非均匀匹配偏差；教学alpha是调参，不是一般置信保证。')}
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name);return ast.get_source_segment(text,n)
def adapt(s):return s.replace('014h','014i').replace('mc-td','bandit').replace('mc_td','bandit')
def main():
 settings=json.loads((P/'settings-014i.json').read_text());topics=tuple(settings);outputs={};count=12
 base=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 publication=node('tests/test_two_tower_models_ml_articles.py','PublicationChecks');helper='editorial/pending-014/preflight-014i/test_bandits.py'
 for topic,data in settings.items():
  lines=len((P/f"preflight-014i/{data['module']}.py").read_text().splitlines())
  head,n=re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",base);assert n==1
  head=head.replace('pending-011','pending-014')+'\nimport random,statistics\narticle_module=m\n'
  class Binding(ast.NodeTransformer):
   def visit_Name(self,n):return ast.copy_location(ast.Name(id='article_module',ctx=n.ctx),n) if n.id==data['module'] else n
  algorithm=ast.unparse(Binding().visit(ast.parse(node(helper,data['testClass']))))
  source=head+'\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(source).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
  outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=source
 assert count==92,count
 outputs['tests/test_bandit_figure_bindings_ml_articles.py']='''"""Production bandit figures; never fall back to manuscripts."""
class ProductionBanditFigures(__import__('test_bandit_figures').BanditFigures):
    production=True
'''
 source=adapt((R/'scripts/publish-mc-td-014h.py').read_text());a,b=source.index('METHODS='),source.index('\ndef sha')
 locators={t:d.get('sourceLocators',{}) for t,d in settings.items()}
 methods={t:'Single AI author. Scoped reading: '+' '.join(locators[t].get(s['id'],s['note']['en']) for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
 source=source[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics})+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+source[b:]
 source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
 replacements=[("evidence['totalTests']==87","evidence['totalTests']==82"),("len(browser['results'])==36","len(browser['results'])==30"),("acceptance['formalTests']==99","acceptance['formalTests']==92"),('all six teaching programs','all five teaching programs'),('Registered six topics','Registered five topics'),('12 numeric/geometry tests and36 responsive cases','12 numeric/geometry tests and30 responsive cases'),('All twelve selected current captures directly viewed; browser inputs bound by SHA before integration.','Ten selected current captures inspected: seven final captures directly viewed, three byte-identical to directly viewed earlier captures; actual byte identity checked. Browser inputs bound by SHA before integration.'),('12数值/几何与36响应式组合通过；12张当前选定图均直接实看，浏览器输入由插图前SHA绑定','12数值/几何与30响应式组合通过；10张当前选定图核看，7张最终图直接查看，3张与此前所看图字节一致并实际核对；浏览器输入由插图前SHA绑定'),(",ROOT/'tests/test_bandit_math_claims_ml_articles.py'",''),("'check-static-object-keys.mjs'):","'check-static-object-keys.mjs','check-bandit-manuscript-math.py'):")]
 for old,new in replacements:assert old in source,old;source=source.replace(old,new)
 outputs['scripts/publish-bandit-014i.py']=source
 source=adapt((R/'scripts/validate-mc-td-stage.py').read_text()).replace('==99','==92').replace("'formalTests':99","'formalTests':92").replace(';99 tests',';92 tests').replace(",'test_bandit_math_claims_ml_articles'",'')
 source=source.replace("['node','--import','tsx','scripts/validate-content.ts']]","['node','--import','tsx','scripts/validate-content.ts'],[str(R/'.venv/bin/python'),'scripts/check-bandit-manuscript-math.py','--output',str(P/'stage-math-014i-reviewed.json')]]")
 source=source.replace("'check-static-object-keys.mjs']]","'check-static-object-keys.mjs','check-bandit-manuscript-math.py']]")
 outputs['scripts/validate-bandit-stage.py']=source
 for name,source in outputs.items():assert not (R/name).exists(),name;ast.parse(source)
 for name,source in outputs.items():
  with (R/name).open('x') as f:f.write(source)
 print('92 formal checks and scoped publisher prepared; no publication.')
if __name__=='__main__':main()
