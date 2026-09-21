"""Prepare four mixed-kind, source-bound prompting candidates and actual-MDX checks."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(name,s):
 with (R/name).open('x') as f:f.write(s)
def node(name,symbol):
 s=(R/name).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==symbol);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-013g.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]+'\nfrom decimal import Decimal\n'
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
 aliases=dict(zip(topics,['cx','pp','sh','st']));count=9
 for t,d in settings.items():
  lines=len((P/f"preflight-013g/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS={d['formulas']};CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-013').replace('KIND="concept"','KIND='+repr(d['kind']))
  algorithm=node('editorial/pending-013/preflight-013g/test_prototypes.py',d['testClass']);algorithm=re.sub(r'\b'+aliases[t]+r'\.', 'article_module.' if t=='prompt-engineering' else 'm.',algorithm)
  if t=='prompt-engineering':h+='\narticle_module=m\n'
  s=h+'\n\n'+algorithm+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
  write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==61,count
 write('tests/test_prompting_figure_bindings_ml_articles.py','''"""Nine independent prompting/geometry checks execute production MDX."""
class ProductionPromptingFigureChecks(__import__('test_prompting_figures').PromptingFigureChecks):
    production=True
''')
 details={
 'in-context-learning':('Finite15-task posterior, ambiguity, repeated noiseless examples, identification, squared-risk identity and likelihood ratios checked. No Transformer mechanism or neural reproduction claim.','核15任务后验、歧义、重复无噪声例、识别、平方风险分解和似然比；不冒充Transformer机制或神经复现。'),
 'prompt-engineering':('Exact binomial order statistics checked by exhaustive small enumerations and independent seeded test simulation. Split IDs, abstention denominators and serialized input checked; input quoting is not a security guarantee.','精确二项最大值与小规模穷举和固定种子独立测试对照；核划分ID、弃答分母、串行化输入，不将引号当安全保证。'),
 'few-shot-prompting':('All24 orders, prior and recency counts, ratio/softmax rank versus probability distinction, wrong labels and incomplete class evidence checked. Empirical paper scope preserved.','核全部24排列、先验近因计数、比值与softmax排名相同但概率不同、错标签和缺类证据；保留论文实证范围。'),
 'structured-output':('Four layer counts11/6/5/2, numeric integer versus boolean, exact long decimals, duplicate/nonfinite/huge exponent/depth/size rejection and bounded retries checked. One authored contract, not a general JSON Schema engine.','核四层11/6/5/2、整数值与布尔、长小数精确运算、重复/非有限/巨指数/深度/大小拒绝及重试预算；单合同非通用schema引擎。')}
 locators={t:{} for t in topics}
 for t,d in settings.items():
  for source in d['sources']:
   if source['id']=='brown-gpt3-2020-v4':locators[t][source['id']]='New scoped reading: viewed PDF6/7 section2 and Figure2.1, read PDF3 Figure1.1 text. No task-specific gradient update; existing Source object preserved.'
   if source['id']=='rfc8259-json':locators[t][source['id']]='New scoped reading: sections4–6 relevant HTML text, duplicate-name SHOULD and interoperability behavior, arrays and numeric grammar opening; existing Source object preserved.'
 methods={t:'Single AI author. '+' '.join(locators[t].get(x['id'],x.get('note',{}).get('en','')) for x in d['sources'])+f" {d['formulas']} paired equations and four explained exercises. "+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-reasoning-013f.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:]
 s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
 for a,b in [('013f','013g'),('==77','==53'),('==89','==61'),('==36','==24'),('all six teaching','all four teaching'),('test_reasoning_figures','test_prompting_figures'),('test_reasoning_figure_bindings','test_prompting_figure_bindings'),('Registered six topics and six new sources','Registered four topics and seven new sources; two existing objects reused'),('11 numeric/geometry tests and36 responsive cases','9 numeric/geometry tests and24 responsive cases'),('Twelve selected final captures','Eight selected final captures'),('11数值/几何与36响应式组合','9数值/几何与24响应式组合'),('实看12张最终图','实看8张最终图'),('render-reasoning-examples','render-prompting-examples'),("front['kind']=='concept'","front['kind'] in ('concept','engineering')"),("len(rows)==6 and len(seen)==6 and not reused","len(rows)==7 and len(seen)==9 and reused=={'brown-gpt3-2020-v4','rfc8259-json'}")]:s=s.replace(a,b)
 write('scripts/publish-prompting-013g.py',s)
 s=(R/'scripts/validate-reasoning-stage.py').read_text()
 for a,b in [('013f','013g'),('publish-reasoning','publish-prompting'),('test_reasoning_figures','test_prompting_figures'),('test_reasoning_figure_bindings','test_prompting_figure_bindings'),('==89','==61'),("'formalTests':89","'formalTests':61"),(';89 tests',';61 tests'),('render-reasoning-examples','render-prompting-examples')]:s=s.replace(a,b)
 write('scripts/validate-prompting-stage.py',s)
 print('Four formal suites plus nine figure checks;61 expected. Mixed kinds and formula counts retained.')
if __name__=='__main__':main()
