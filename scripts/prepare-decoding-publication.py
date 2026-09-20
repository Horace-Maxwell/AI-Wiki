"""Prepare formal 013c checks and guarded candidate publication once."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013';settings=json.loads((P/'settings-013c.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]+'from collections import defaultdict\n'
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
count=9
for (topic,data),alias in zip(settings.items(),['sp','tm','tr','cd']):
 lines=len((P/f"preflight-013c/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-013')
 algorithm=node('editorial/pending-013/preflight-013c/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==61,count
write('tests/test_decoding_figure_bindings_ml_articles.py','''"""Nine independent probability/geometry checks execute production MDX."""
class ProductionDecodingFigureChecks(__import__('test_decoding_figures').DecodingFigureChecks):
    production=True
''')
methods={
'speculative-decoding':'Single AI author read Leviathan section2.2 text and PDF3/4 Algorithm1/cost assumptions; Chen v1 PDF3/4 Algorithm2 and scoring qualifications. Eight paired equations and four explained exercises. Original actual block sampler checked by exact enumeration of all27 length-three output probabilities, quarter-grid distributions including zero support and seeded4000 samples. Opposite paper notation reconciled; iid cost curve separate from prefix-varying Markov experiment. No GPU speed or KV rollback implementation.',
'sampling-temperature':'Single AI author read Holtzman v2 PDF4–6 sections3.1–3.3 and Fan PDF5/6 section5.4. Seven paired equations and four explained exercises. Original finite logits, analytic derivatives versus central differences, shift/rank checks, zero-temperature ties, high-temperature limit and extreme subtraction-overflow correction. Fixed support assumptions and confidence-versus-correctness counterexample. No quality benchmark or learned calibration.',
'top-k-top-p':'Single AI author read Fan ACL2018 PDF5/6 section5.4 and Holtzman v2 PDF4–6 nucleus definition, renormalization and comparison. Six paired equations and four explained exercises. Original exact-size stable-tie top-k and minimal-prefix top-p, crossing-token, endpoint/full-support checks and actual noncommuting temperature0.5/nucleus0.6 counterexample. One-step TV bound not sequence quality; no generation benchmark.',
'decoding-constraints':'Single AI author read Hokamp ACL2017 PDF3/4 Algorithm1/Figure3 plus selected3.1/3.2 text, and Post NAACL2018 PDF3/4 sections3–3.3/Figure2. Seven paired equations and four explained exercises. Original AB automaton, all short sequences, six valid length-three probabilities, exact future mass, conditioning products and beam counterexample. Per-state beam uses more slots and is not full GBS/DBA; no universal optimality or performance claim.'}
cn=['核接受重叠与正差剩余、零支持、真实分块27输出精确穷举及4000样本；iid成本与前缀变化的Markov实验分开，未实现GPU服务。','核固定有限logit/支持集、熵和概率导数、有限差分、平移/排序、并列极限与极端溢出；错误最高分例区分熵和正确性。','核固定大小和平局约定、跨阈值条目、端点1、单步TV及真实.6核顺序反例；不把截断视为事实过滤。','核AB连续性自动机、六合法输出总.37、全局束.072与分状态.224、未来质量与条件连乘；计算预算不同，不冒充GBS/DBA。']
s=(R/'scripts/publish-training-data-013a.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS={}\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('013a','013c'),('==41','==53'),('==47','==61'),('==18','==24'),('all three teaching','all four teaching'),('test_training_data_figures','test_decoding_figures'),('test_training_data_figure_bindings','test_decoding_figure_bindings'),("len(rows)==3 and len(seen)==6 and reused=={'scaling-hoffmann-2022-v1','scaling-kaplan-2020-v1','pretraining-gpt3-neurips2020'}",'len(rows)==6 and len(seen)==6 and not reused'),('Registered three topics and three new sources; reused three unchanged objects','Registered four topics and six new sources')]:s=s.replace(a,b)
s=s.replace("'render-training-data-examples.py'","'render-decoding-examples.py','render-training-data-examples.py'")
s=s.replace("front['kind']==('engineering' if topic=='data-deduplication' else 'concept')","front['kind']=='concept'")
s=s.replace('and18 responsive','and24 responsive').replace('Six final Chinese-mobile/English-desktop','Eight final Chinese-mobile/English-desktop').replace('18响应式','24响应式').replace('实看6张','实看8张')
write('scripts/publish-decoding-013c.py',s)
s=(R/'scripts/validate-training-data-stage.py').read_text()
for a,b in [('013a','013c'),('publish-training-data','publish-decoding'),('test_training_data_figures','test_decoding_figures'),('test_training_data_figure_bindings','test_decoding_figure_bindings'),('==47','==61'),("'formalTests':47","'formalTests':61"),(';47 tests',';61 tests')]:s=s.replace(a,b)
s=s.replace("'render-training-data-examples.py'","'render-decoding-examples.py','render-training-data-examples.py'")
write('scripts/validate-decoding-stage.py',s)
print('Four formal suites plus nine figure checks;61 expected.')
