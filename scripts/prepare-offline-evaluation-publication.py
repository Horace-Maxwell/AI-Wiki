"""Create production-only 015g checks and guarded publisher, once; no publishing."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
'offline-rl':('Fixed targets, terminal masks, full tabular CQL(H) gradients, regularizer shift invariance and supported backups independently checked.24 seed/coverage settings retain ordinary-fit failures, stronger-penalty opportunity cost and predicted/real value differences. Two indistinguishable logged worlds have different optimal values. No new interaction in fitting or unconditional lower-bound claim.', '独立核固定targets、真终止、表格CQL(H)完整梯度、正则平移不变与支持集备份；24种子/覆盖设置保留普通拟合失败、强惩罚机会成本及预测/真实差距。两世界同日志但最优不同，拟合不增加交互，不作无条件下界承诺。'),
'off-policy-evaluation':('Fixed target and independent fitted-Q/evaluation logs. Five-path exact enumeration checks IS/PDIS/DR expectations, correct-Q/wrong-propensity robustness, both-wrong bias, normalization and clipping bias, and residual reward variance. All8seeds retained; high empirical ESS does not certify rare-action coverage. Zero WIS denominator is undefined, not zero value; no deployment guarantee.', '固定目标、独立Q拟合与评价日志；五路径精确枚举核IS/PDIS/DR期望、正确Q配错误propensity、皆错偏差、归一化/截断偏差及奖励残余方差。全部8种子保留，高经验ESS不证罕见动作覆盖；WIS零分母未定义，不伪造零值或部署保证。')}
COMPACT='''def compact(result):
 if 'estimates' not in result:return result
 return {**result,'estimates':{k:v for k,v in result['estimates'].items() if k!='rows'}}
def figure_default(topic,data):
 row=next(r for r in data['result']['runs'] if r['seed']==0 and (topic!='offline-rl' or r['rare_probability']==.05))
 return compact(row)
'''
def main():
 settings=json.loads((P/'settings-015g.json').read_text());out={}
 support='''"""Only actual production MDX; no draft/prototype fallback."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\\n(.*?)\\n```',path.read_text(),re.S)[1]+'\\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
'''+COMPACT+'''def article_output(module):return compact(module.experiment())
F,O=map(load,('offline-rl','off-policy-evaluation'))
'''
 out['tests/offline_evaluation_article_support.py']=support
 s=(P/'test-offline-evaluation-015g.py').read_text();a=s.index('P=Path(');b=s.index('\n\ndef all_paths',a)
 s=s[:a]+'from offline_evaluation_article_support import F,O\nRESULTS={}'+s[b:]
 s=s[:s.index("if __name__=='__main__':")]+'''def tearDownModule():
 import tempfile
 output=Path(os.environ['AIWIKI_015G_SEED_REPORT']) if 'AIWIKI_015G_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015g-seeds-'))/'results.json'
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\\n')
if __name__=='__main__':unittest.main()
'''
 out['tests/test_offline_evaluation_math_ml_articles.py']=s
 template=(R/'tests/test_mcts_ml_articles.py').read_text().replace('tree_planning_article_support','offline_evaluation_article_support')
 for t,sp in settings.items():
  n=len((P/f'program-templates-015g/{t}.py').read_text().splitlines())
  s=template.replace("TOPIC='mcts';FORMULAS=6;CODE_LINES=103;name='C'",f"TOPIC={t!r};FORMULAS={sp['formulas']};CODE_LINES={n};name={sp['module']!r}");assert s!=template
  out[f'tests/test_{t.replace("-","_")}_ml_articles.py']=s
 out['tests/test_offline_evaluation_figure_bindings_ml_articles.py']='''"""Production-only offline learning/OPE figure bindings."""
class ProductionOfflineEvaluationFigures(__import__('test_offline_evaluation_figures').OfflineEvaluationFigures):
 production=True
'''
 s=(R/'scripts/publish-model-planning-015d.py').read_text().replace('015d','015g').replace('model-planning','offline-evaluation').replace('model_planning','offline_evaluation')
 s=re.sub(r'^TOPICS=.*$',"TOPICS=('offline-rl','off-policy-evaluation')",s,count=1,flags=re.M);a=s.index('METHODS=');b=s.index('\ndef sha',a)
 methods={t:'Single AI author. Scoped reading: '+' '.join(x['note']['en'] for x in sp['sources'])+f" {sp['formulas']} paired equations and four explained exercises. "+DETAILS[t][0] for t,sp in settings.items()}
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in settings})+'\nSOURCE_LOCATORS={}\n'+COMPACT+'def demo_output(module):return compact(module.experiment())\n'+s[b:]
 for a,b in [('len(rows)==3 and len(seen)==3','len(rows)==4 and len(seen)==4'),('All six selected current captures directly viewed; revised English titles resolve the retained initial clipping failure.','All six selected current captures directly viewed; no figure failure or post-capture asset edit in this group.'),('六张当前选定图均直接实看，英文标题修订已解决保留的初次裁切失败','六张当前选定图均直接实看，本组没有图形失败或捕获后资产修改'),('Registered two topics and three new sources','Registered two topics and four new sources')]:assert a in s,a;s=s.replace(a,b)
 out['scripts/publish-offline-evaluation-015g.py']=s
 s=(R/'scripts/validate-model-planning-stage.py').read_text().replace('015d','015g').replace('015D','015G').replace('model-planning','offline-evaluation').replace('model_planning','offline_evaluation')
 out['scripts/validate-offline-evaluation-stage.py']=s
 for p,s in out.items():assert not (R/p).exists(),p;ast.parse(s)
 for p,s in out.items():
  with (R/p).open('x') as f:f.write(s)
 print('21 math/probability+12 publication+9 figures=42checks; not published.')
if __name__=='__main__':main()
