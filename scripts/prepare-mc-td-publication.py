"""Prepare 99 formal checks and a source-scoped 014h candidate publisher."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
DETAILS={
'monte-carlo-rl':('Checked backward returns by direct sums, chronological first visits, repeat counts, episode reset, missing samples, incomplete-episode failure, seeded training and independent evaluation. Hand path and training policy are different experiments.','直接求和核逆推回报、时间顺序首次访问、重复计数、回合重置、无样本、未完成回合报错、固定种子训练与独立评估；手算轨迹与训练策略是两个实验。'),
'temporal-difference':('Checked ordered TD updates, two-episode reward propagation, true termination versus cutoff bootstrap, diminishing visit steps and seeded training. Exact arithmetic verifies conditional bias and an unbiased TD target with larger variance than a return.','核顺序TD更新、两回合奖励传播、终止与截断自举、递减访问步长和固定种子训练；精确算术核条件偏差及无偏TD目标方差仍可更大的反例。'),
'sarsa':('Checked sampled-action targets, pre-update action reuse, greedy tie sampling, epsilon endpoints, terminal and cutoff actions, seeded control and a separate fixed-epsilon policy oracle. Fixed epsilon is not GLIE; action values are not state values.','核采样动作目标、更新前动作复用、贪心同分采样、epsilon端点、终止/截断动作、固定种子控制与独立固定epsilon策略参照；固定epsilon不是GLIE，动作价值不是状态价值。'),
'n-step-returns':('Checked fixed-table target matrices, online bootstrap timing, terminal flush, large horizons, cutoff, integer-domain validation and update availability. Exact exhaustive paths verify a fixed-table bias bound; no adaptive-table theorem is claimed.','核固定表目标矩阵、在线自举时机、终止收尾、大步数、截断、整数定义域和更新可用时刻；精确穷举路径核固定表偏差界，不称为自适应表定理。'),
'eligibility-traces':('Checked accumulating versus replacing traces at repeated states, nonzero initial values, shared final TD errors, lambda zero, trace decay and episode reset. Tabular conventional traces only; no Dutch trace or true-online implementation.','核重复状态累积/替换迹、非零初值、相同最终TD误差、lambda零、迹衰减与回合重置；仅表格普通迹，没有Dutch迹或true-online实现。'),
'td-lambda':('Checked finite mixture tail weights and sum, all lambda endpoints, forward-backward equality under frozen values, Fraction return enumeration and ordinary online discrepancies. Complete episodes only; no equivalence claim for changing online tables or TD(1) sample means.','核有限混合尾权重与总和、lambda端点、冻结价值下前后向相等、Fraction回报枚举与普通在线差异；仅完整回合，不宣称在线变表或TD(1)与样本平均等价。')}
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name)
 return ast.get_source_segment(text,n)
def adapt(s):return s.replace('014g','014h').replace('rl-foundations','mc-td').replace('rl_foundations','mc_td')
def main():
 settings=json.loads((P/'settings-014h.json').read_text());topics=tuple(settings);outputs={}
 base=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 publication=node('tests/test_two_tower_models_ml_articles.py','PublicationChecks');count=15
 helper_path='editorial/pending-014/preflight-014h/test_mc_td.py';helpers='\n\n'.join(node(helper_path,n) for n in ['close','invalid_sequences','weighted_returns'])
 for topic,data in settings.items():
  lines=len((P/f"preflight-014h/{data['module']}.py").read_text().splitlines())
  head,n=re.subn(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",base);assert n==1
  head=head.replace('pending-011','pending-014')+'\nimport random\narticle_module=m\n'
  class ModuleBinding(ast.NodeTransformer):
   def visit_Name(self,n):return ast.copy_location(ast.Name(id='article_module',ctx=n.ctx),n) if n.id==data['module'] else n
  algorithm=ast.unparse(ModuleBinding().visit(ast.parse(node(helper_path,data['testClass']))))
  source=head+'\n'+helpers+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(source).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
  outputs[f'tests/test_{topic.replace("-","_")}_ml_articles.py']=source
 assert count==99,count
 outputs['tests/test_mc_td_math_claims_ml_articles.py']=(P/'preflight-014h/test_math_claims.py').read_text()
 outputs['tests/test_mc_td_figure_bindings_ml_articles.py']='''"""Production MC/TD figures; never use draft fallback."""
class ProductionMCTDFigures(__import__('test_mc_td_figures').MCTDFigures):
    production=True
'''
 source=adapt((R/'scripts/publish-rl-foundations-014g.py').read_text());start,end=source.index('METHODS='),source.index('\ndef sha')
 locators={t:d.get('sourceLocators',{}) for t,d in settings.items()}
 methods={t:'Single AI author. Scoped reading: '+' '.join(locators[t].get(s['id'],s['note']['en']) for s in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,d in settings.items()}
 checks={t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in topics}
 source=source[:start]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+source[end:]
 source=re.sub(r'^TOPICS=.*$','TOPICS='+repr(topics),source,count=1,flags=re.M)
 replacements=[("evidence['totalTests']==84","evidence['totalTests']==87"),("acceptance['formalTests']==96","acceptance['formalTests']==99"),('len(rows)==3 and len(seen)==4','len(rows)==4 and len(seen)==5'),('Twelve selected current captures visually checked: eight byte-identical to viewed initial images and four reviewed final images; line-wrap revisions retained.','All twelve selected current captures directly viewed; browser inputs bound by SHA before integration.'),('12张当前选定图实看，其中8张与初图字节相同、4张最终图重新实看，分行修订已保全','12张当前选定图均直接实看，浏览器输入由插图前SHA绑定'),('Registered six topics and three new sources;','Registered six topics and four new sources;'),("ROOT/'tests/test_mc_td_figure_bindings_ml_articles.py']","ROOT/'tests/test_mc_td_figure_bindings_ml_articles.py',ROOT/'tests/test_mc_td_math_claims_ml_articles.py']")]
 for a,b in replacements:assert a in source,a;source=source.replace(a,b)
 outputs['scripts/publish-mc-td-014h.py']=source
 source=adapt((R/'scripts/validate-rl-foundations-stage.py').read_text()).replace('==96','==99').replace("'formalTests':96","'formalTests':99").replace(';96 tests',';99 tests').replace("['test_mc_td_figure_bindings_ml_articles']","['test_mc_td_figure_bindings_ml_articles','test_mc_td_math_claims_ml_articles']")
 outputs['scripts/validate-mc-td-stage.py']=source
 for name,source in outputs.items():assert not (R/name).exists(),name;ast.parse(source)
 for name,source in outputs.items():
  with (R/name).open('x') as f:f.write(source)
 print('99 formal checks and source-scoped publisher prepared; no publication.')
if __name__=='__main__':main()
