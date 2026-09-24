"""Create guarded 015i production checks once; does not publish."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-015'
DETAILS={
'hierarchical-rl':('Initiation, termination after at least one step and discounted exit kernels checked by geometric duration and primitive Bellman identities. All24 sampled models retain signed prediction errors; model construction and decision counts separated. Restricted options lose value. Not an Option-Critic training reproduction.','起始集、至少一步后终止和折扣退出核用几何持续时间与原始Bellman等式核验。全部24采样模型保留正负预测误差，建模成本与决策数分开；受限选项损失价值，不冒称Option-Critic训练复现。'),
'safe-rl':('Exact two-stage policy mixtures checked against budget vertices and analytic frontier. All8 empirical models retain five true budget failures. Expected cost does not imply pathwise safety; dual average and last policy differ. Original finite model, not CPO or a deployment safety certificate.','精确两阶段策略混合以预算顶点和解析前沿核验。八个经验模型的五次真实超支保留；期望成本不保证逐轨迹安全，双重更新平均与末轮不同。原创有限模型，不冒称CPO或部署安全证书。'),
'rl-evaluation':('Synthetic six-task data, four training units and ten episodes per unit clearly separated. Floor-trim IQM, task-mean median, half-ties and strict profiles checked independently. All8 seed intervals retained; fixed-task independent-column bootstrap does not establish population or small-sample coverage. No upstream execution or actual RL training.','合成六任务数据、四训练单位和各十回合明确区分。向下取整截尾IQM、任务均值中位数、半权平局与严格profile独立核验；八种子区间保留，固定任务独立列bootstrap不证明总体或小样本覆盖。未执行上游代码或实际RL训练。')}
COMPACT='''def compact(result):
 result={k:v for k,v in result.items() if k not in ('episode_returns','bootstrap_draws','raw_scores')}
 if 'dual' in result:result['dual']={k:v for k,v in result['dual'].items() if k!='trace'}
 return result
def figure_default(topic,data):
 row=next(x for x in data['result']['runs'] if x['seed']==0 and (topic!='hierarchical-rl' or x['samples_per_option_start']==32))
 return compact(row)
'''
def main():
 settings=json.loads((P/'settings-015i.json').read_text());out={}
 old=(R/'tests/imitation_article_support.py').read_text();a=old.index('def compact(')
 out['tests/rl_scope_article_support.py']=old[:a]+COMPACT+"def article_output(module):return compact(module.experiment())\nH,S,E=map(load,('hierarchical-rl','safe-rl','rl-evaluation'))\n"
 s=(P/'test-rl-scope-015i.py').read_text();a=s.index('P=Path(');b=s.index('RESULTS={}',a)
 s=s[:a]+'from rl_scope_article_support import H,S,E\n'+s[b:]
 s=s[:s.index("if __name__=='__main__':")]+'''def tearDownModule():
 import tempfile
 output=Path(os.environ['AIWIKI_015I_SEED_REPORT']) if 'AIWIKI_015I_SEED_REPORT' in os.environ else Path(tempfile.mkdtemp(prefix='aiwiki-015i-seeds-'))/'results.json'
 with output.open('x') as f:json.dump(RESULTS,f,indent=2);f.write('\\n')
if __name__=='__main__':unittest.main()
'''
 out['tests/test_rl_scope_math_ml_articles.py']=s
 template=(R/'tests/test_imitation_learning_ml_articles.py').read_text().replace('imitation_article_support','rl_scope_article_support')
 for t,sp in settings.items():
  n=len((P/f'program-templates-015i/{t}.py').read_text().splitlines())
  s=re.sub(r'^TOPIC=.*$',f"TOPIC={t!r};FORMULAS={sp['formulas']};CODE_LINES={n};name={sp['module']!r};KIND={sp['kind']!r}",template,count=1,flags=re.M)
  out[f'tests/test_{t.replace("-","_")}_ml_articles.py']=s
 out['tests/test_rl_scope_figure_bindings_ml_articles.py']='''"""Production-only original temporal abstraction and evaluation figures."""
class ProductionRLScopeFigures(__import__('test_rl_scope_figures').RLScopeFigures):
 production=True
'''
 s=(R/'scripts/publish-imitation-015h.py').read_text()
 for a,b in [('015h','015i'),('imitation_article','rl_scope_article'),('test_imitation','test_rl_scope'),('render-imitation','render-rl-scope'),('publish-imitation','publish-rl-scope'),('checkpoint-015i-drafts-complete','checkpoint-015i-drafts'),('manuscripts-015i-initial','manuscripts-015i-review')]:s=s.replace(a,b)
 s=re.sub(r'^TOPICS=.*$',"TOPICS=('hierarchical-rl','safe-rl','rl-evaluation')",s,count=1,flags=re.M)
 a=s.index('METHODS=');b=s.index('\ndef sha',a)
 methods={t:'Single AI author. Scoped reading: '+' '.join(x['note']['en'] for x in sp['sources'])+' Seven paired equations and four explained exercises. '+DETAILS[t][0] for t,sp in settings.items()}
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=DETAILS[t][0],zh=DETAILS[t][1])] for t in settings})+'\nSOURCE_LOCATORS={}\n'+COMPACT+'def demo_output(module):return compact(module.experiment())\n'+s[b:]
 s=s.replace("evidence['totalChecks']==31","evidence['totalChecks']==40").replace("len(browser['results'])==12","len(browser['results'])==18").replace("acceptance['formalTests']==43","acceptance['formalTests']==58")
 s=s.replace('len(rows)==4 and len(seen)==4','len(rows)==6 and len(seen)==6').replace('both teaching programs','all three teaching programs')
 s=s.replace('9 numeric/geometry tests and12','10 numeric/geometry tests and18').replace('All six selected current captures directly viewed after correcting the retained initial transfer color-domain failure.','All nine selected current captures directly viewed; no figure failure or post-capture asset edit in this group.')
 s=s.replace('9数值/几何与12','10数值/几何与18').replace('六张当前选定图均直接实看，初次数值色标越界已修正并保留失败资产','九张当前选定图均直接实看，本组没有图形失败或捕获后资产修改').replace('Registered two topics and four new sources','Registered three topics and six new sources')
 out['scripts/publish-rl-scope-015i.py']=s
 s=(R/'scripts/validate-imitation-stage.py').read_text()
 for a,b in [('015h','015i'),('015H','015I'),('imitation_article','rl_scope_article'),('test_imitation','test_rl_scope'),('validate-imitation','validate-rl-scope'),('publish-imitation','publish-rl-scope'),('checkpoint-015i-drafts-complete','checkpoint-015i-drafts'),('manuscripts-015i-initial','manuscripts-015i-review')]:s=s.replace(a,b)
 s=s.replace('==43','==58').replace('formalTests=43','formalTests=58').replace('43 formal checks;24','58 formal checks;33').replace('22 math/training,12 publication and9','30 math/statistics,18 publication and10')
 out['scripts/validate-rl-scope-stage.py']=s
 for path,text in out.items():assert not (R/path).exists(),path;ast.parse(text)
 for path,text in out.items():
  with (R/path).open('x') as f:f.write(text)
 print('30 math/statistics+18 publication+10 figures=58 formal checks prepared; not published.')
if __name__=='__main__':main()
