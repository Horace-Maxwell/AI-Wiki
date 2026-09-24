"""Generate guarded 015h production checks and publisher once, without applying."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
'imitation-learning':('Expert/learner distributions, the conditional cost bounds, execution versus labels and equal-budget comparisons checked. Closed-form and exhaustive actuator calculations verify exact cost; evaluation replacement cannot alter fitting. All8seeds retain two final-iterate failures, and 416-per-arm/shared32/total800 queries are distinct. Not a neural BC or universal DAgger guarantee.','专家/学习者分布、条件性成本界、执行与标签及同预算比较逐项核；封闭式和噪声枚举核精确成本，替换评价不改拟合。八种子保留末轮两失败，416每臂/32共享/800总查询分开，不冒称神经BC或普适DAgger保证。'),
'inverse-rl':('Known-policy constraints, finite deterministic MaxEnt gradients/covariance Hessian, fixed constant/temperature and terminal shaping conditions independently checked. Enumeration agrees with backward planning; stochastic reweighting does not invent control. All8seeds retain three changed-map failures. True reward is absent from fitting, and author-copy convexity wording is corrected by derivation.','已知策略约束、有限确定MaxEnt梯度/协方差Hessian、常数/温度及末端势条件独立核；枚举与反向规划一致，随机重权不赋予不存在的控制。八种子保留三迁移失败，真实奖励不入拟合，作者稿凸性措辞以独立推导校正。')}
COMPACT='''def compact(result):
 return {k:v for k,v in result.items() if k not in ('initial_trace','traces','initial_counts')}
def figure_default(topic,data):return compact(data['result']['runs'][0])
'''
def main():
 settings=json.loads((P/'settings-015h.json').read_text());out={}
 out['tests/imitation_article_support.py']='''"""Load only actual production MDX, without draft fallback."""
from pathlib import Path
import re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 path=ROOT/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\\n(.*?)\\n```',path.read_text(),re.S)[1]+'\\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
'''+COMPACT+'''def article_output(module):return compact(module.experiment())
I,R=map(load,('imitation-learning','inverse-rl'))
'''
 s=(P/'test-imitation-015h.py').read_text();a=s.index('P=Path(');b=s.index('RESULTS={}',a)
 s=s[:a]+'from imitation_article_support import I,R\n'+s[b:]
 s=s[:s.index("if __name__=='__main__':")]+'''def tearDownModule():
 import tempfile
 output=Path(os.environ['AIWIKI_015H_SEED_REPORT']) if 'AIWIKI_015H_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015h-seeds-'))/'results.json'
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\\n')
if __name__=='__main__':unittest.main()
'''
 out['tests/test_imitation_math_ml_articles.py']=s
 template=(R/'tests/test_offline_rl_ml_articles.py').read_text().replace('offline_evaluation_article_support','imitation_article_support')
 for t,sp in settings.items():
  n=len((P/f'program-templates-015h/{t}.py').read_text().splitlines())
  s=re.sub(r"TOPIC='offline-rl';FORMULAS=6;CODE_LINES=133;name='F'",f"TOPIC={t!r};FORMULAS={sp['formulas']};CODE_LINES={n};name={sp['module']!r}",template);assert s!=template
  out[f'tests/test_{t.replace("-","_")}_ml_articles.py']=s
 out['tests/test_imitation_figure_bindings_ml_articles.py']='''"""Production-only original imitation figures."""
class ProductionImitationFigures(__import__('test_imitation_figures').ImitationFigures):
 production=True
'''
 s=(R/'scripts/publish-offline-evaluation-015g.py').read_text().replace('015g','015h').replace('offline-evaluation','imitation').replace('offline_evaluation','imitation').replace('2026-09-23','2026-09-24').replace('checkpoint-015h-drafts.json','checkpoint-015h-drafts-complete.json')
 s=re.sub(r'^TOPICS=.*$',"TOPICS=('imitation-learning','inverse-rl')",s,count=1,flags=re.M);a=s.index('METHODS=');b=s.index('\ndef sha',a)
 methods={t:'Single AI author. Scoped reading: '+' '.join(x['note']['en'] for x in sp['sources'])+f" {sp['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,sp in settings.items()}
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in settings})+'\nSOURCE_LOCATORS={}\n'+COMPACT+'def demo_output(module):return compact(module.experiment())\n'+s[b:]
 s=s.replace("evidence['totalChecks']==30","evidence['totalChecks']==31").replace("acceptance['formalTests']==42","acceptance['formalTests']==43").replace('All six selected current captures directly viewed; no figure failure or post-capture asset edit in this group.','All six selected current captures directly viewed after correcting the retained initial transfer color-domain failure.').replace('六张当前选定图均直接实看，本组没有图形失败或捕获后资产修改','六张当前选定图均直接实看，初次数值色标越界已修正并保留失败资产')
 out['scripts/publish-imitation-015h.py']=s
 s=(R/'scripts/validate-offline-evaluation-stage.py').read_text().replace('015g','015h').replace('015G','015H').replace('offline-evaluation','imitation').replace('offline_evaluation','imitation').replace('2026-09-23','2026-09-24').replace('==42','==43').replace('formalTests=42','formalTests=43').replace('42 formal','43 formal').replace('21 math/training','22 math/training').replace('checkpoint-015h-drafts.json','checkpoint-015h-drafts-complete.json')
 out['scripts/validate-imitation-stage.py']=s
 for path,text in out.items():assert not (R/path).exists(),path;ast.parse(text)
 for path,text in out.items():
  with (R/path).open('x') as f:f.write(text)
 print('22 math/control+12 publication+9 figures=43 formal checks prepared; not published.')
if __name__=='__main__':main()
