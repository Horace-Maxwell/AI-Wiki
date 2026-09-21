"""Prepare explicit reliability suites and a guarded publisher without publication."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(path,s):
 with (R/path).open('x') as f:f.write(s)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-013h.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
 count=11
 for t,d in settings.items():
  lines=len((P/f"preflight-013h/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-013').replace('KIND="concept"','KIND='+repr(d['kind']))+'\narticle_module=m\n'
  algo=node('editorial/pending-013/preflight-013h/test_reliability.py',d['testClass']);algo=re.sub(r'\b'+re.escape(d['module'])+r'\.', 'article_module.',algo)
  s=h+'\n'+algo+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef));write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==89,count
 write('tests/test_reliability_figure_bindings_ml_articles.py','"""Production-MDX reliability figure binding and independent geometry checks."""\nclass ProductionReliabilityFigureChecks(__import__(\'test_reliability_figures\').ReliabilityFigureChecks):\n    production=True\n')
 details={
 'llm-hallucinations':('Truth, document support and sample agreement separated; 1/2/1/1 detection counts, undefined abstention metrics and authored evidence checked.','核真实/文档支持/样本一致性、1/2/1/1检测计数、拒答空分母及原创证据。'),
 'llm-calibration':('Binary answer event, convex inverse-temperature fitting, endpoints, stable ranking, bin cancellation and distribution shift checked; explicit L1 ECE differs from cited squared convention.','核二元答案事件、凸逆温度拟合、端点、排序、分箱抵消及分布变化；L1 ECE与来源平方约定分开。'),
 'llm-distillation':('Exact four-state forward/reverse KL and analytic gradients checked against finite differences; capacity restriction and symmetric stationary failure explicit. No MiniLLM reproduction.','四状态正反KL及解析梯度与有限差分核对；明确容量限制及对称驻点失败，不冒充MiniLLM复现。'),
 'model-merging':('Permutation collapse, independent quadratic identity, TIES magnitude sign election, nonzero denominator, ties and zero-sum convention checked.','核置换退化、独立二次恒等式、TIES按幅度和选符号、非零分母、平局及零和约定。'),
 'reasoning-evaluation':('All small arithmetic combinations, answer-changing variants, equal totals/different slices, paired outcomes and correlated-template scope checked. Rule programs are not LLMs.','核全部小算术组合、答案变化、同分异错、配对结果及相关模板范围；规则程序不冒充LLM。'),
 'llm-limitations':('Eight-world Bayes ceiling independently checked by enumerating decision rules; conditional entropy, field loss, perfect-oracle scope and prior reversal checked.','独立枚举决策规则核八世界Bayes上限；核条件熵、字段丢失、完美oracle范围及先验反转。')}
 locators={t:{} for t in topics};locators['llm-distillation']['distilling-knowledge-2015-v1']='New reading: viewed PDF2/3, temperature-softened targets and T squared gradient compensation. Existing Source object preserved.';locators['llm-limitations']['brown-gpt3-2020-v4']='New reading: viewed PDF33, contamination-analysis limitations and opening of section5 historical model limitations. Existing Source object preserved.'
 methods={t:'Single AI author. '+' '.join(locators[t].get(x['id'],x.get('note',{}).get('en','')) for x in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-prompting-013g.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:];s=re.sub(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M)
 for a,b in [('013g','013h'),('prompting','reliability'),('==53','==77'),('==61','==89'),('==24','==36'),('all four teaching','all six teaching'),('Registered four topics and seven new sources','Registered six topics and eleven new sources'),('9 numeric/geometry tests and24 responsive cases','11 numeric/geometry tests and36 responsive cases'),('Eight selected final captures','Twelve selected final captures'),('9数值/几何与24响应式组合','11数值/几何与36响应式组合'),('实看8张最终图','实看12张最终图'),("len(rows)==7 and len(seen)==9 and reused=={'brown-gpt3-2020-v4','rfc8259-json'}","len(rows)==11 and len(seen)==13 and reused=={'brown-gpt3-2020-v4','distilling-knowledge-2015-v1'}")]:s=s.replace(a,b)
 write('scripts/publish-reliability-013h.py',s)
 s=(R/'scripts/validate-prompting-stage.py').read_text()
 for a,b in [('013g','013h'),('prompting','reliability'),('==61','==89'),("'formalTests':61","'formalTests':89"),(';61 tests',';89 tests')]:s=s.replace(a,b)
 write('scripts/validate-reliability-stage.py',s)
 print('Six formal article suites plus11 figure checks;89 expected.')
if __name__=='__main__':main()
