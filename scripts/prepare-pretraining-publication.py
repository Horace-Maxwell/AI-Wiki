"""Prepare seven formal suites and guarded012i publication tools once."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';settings=json.loads((P/'settings-012i.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
count=15
for (topic,data),alias in zip(settings.items(),['e','b','g','t','o','n','m']):
 lines=len((P/f"preflight-012i/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012i/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 s=h+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',s)
assert count==99,count
write('tests/test_pretraining_figure_bindings_ml_articles.py','''"""Fifteen independent figure checks execute published MDX."""
class ProductionPretrainingFigureChecks(__import__('test_pretraining_figures').PretrainingFigureChecks):
    production=True
''')
methods={
'encoder-decoder-llm':'Single AI author checked BART2.1 and T5 architecture comparison3.2.1, including source/target visibility. Six paired equations and four explained exercises; three-parameter cross-attention readout, all gradient finite differences, conditional normalization and source swaps. Identity encoder and fixed positional retrieval template; direct lookup already solves the task, not a full Transformer.',
'bert':'Single AI author checked BERT3.1 and5.1/Table5 plus previously read RoBERTa4.2. Six paired equations and four explained exercises distinguish selected labels,80/10/10 corruption, unchanged random outcomes and NSP sampling labels. Bernoulli toy selection is not the original generator rounding; two-topic Bayes accuracy0.75 is not BERT performance.',
'gpt':'Single AI author checked original GPT3.1-3.3/4.1, GPT2 task conditioning and GPT3 conference section2 definitions. Six paired equations and four explained exercises; scalar logistic pretraining/adaptation and separate fixed-rule Bayes conditioning. Gradient checks and exact posterior81/82; not GPT internal inference or a controlled performance comparison of prompting versus tuning.',
't5':'Single AI author additionally read T5 text interface2.4, training3.1.2, objective3.1.4, span3.3.4 and final recipe3.7; BART2.2 provides a different reconstruction target. Six paired equations and four explained exercises; exact sentinel transform/inverse, all32 five-token mask subsets and token budgets excluding EOS. Supplied spans, not T5 random sampling or neural training.',
'pretraining-objectives':'Single AI author compared specified GPT/BERT/T5 objective definitions. Six paired equations and four explained exercises independently derive conditional-entropy plus KL, noisy-parity chain rule and conditional mutual information. Eight-state exact enumeration, positive probabilities and independent-noise control; losses use different visible evidence and do not rank trained models.',
'next-token-prediction':'Single AI author checked original GPT causal objective and T5 teacher forcing/packing description. Six paired equations and four explained exercises; BOS/EOS labels, independent-document mask, add-one bigram counts, token/document averaging and finite-sequence probability mass with termination. Not T5 packing code or a language benchmark; removed edges are not observed prediction errors.',
'masked-language-modeling':'Single AI author checked BERT corruption definition and ACL2020 MLM scoring PLL/sections2.1-2.3. Six paired equations and four explained exercises; compatible two-piece conditional oracle, overlapping-product mass148/99, changed joint after normalization, PPPL units and candidate reranking. Independent-control table and invalid inputs checked; no BERT model execution or fluency benchmark.'}
cn=[
'核独立源/目标可见性、TxS交叉注意力、移位与padding；三标量差分和源交换，固定模板已给请求位置，非完整Transformer。',
'核选中/输入破坏/原标签分离，V10不变.11、显式mask总体.12；随机负例不是语义负例，NSP .75只是toy。',
'核负对数最小化符号、w趋±log9、微调与固定Bayes两机制分开；81/82后验仍含观测噪声，不断言GPT内部算法。',
'核哨兵顺序及逆变换、所有32选择子集、500/75/25预算450/101；长度不含EOS，iid基线与最终15%均长3分开。',
'核含噪XOR、条件熵+KL、链式法则及条件互信息；不同信息/单位的loss不能排名BERT/GPT/T5。',
'核BOS输入/EOS输出、文档分块mask、token/doc分母、EOS几何终止与空生成串；bigram只是基线。',
'核PLL逐位置条件与wholemask边缘差异、相容也未必归一、归一不恢复joint、PPPL分母平方关系和候选覆盖限制。']
locators={}
for topic in topics:
 row={}
 ids={s['id'] for s in settings[topic]['sources']}
 if 'positions-t5-jmlr2020' in ids:
  sections={'encoder-decoder-llm':'3.2.1 and PDF16 architecture figure','t5':'2.4,3.1.2,3.1.4,3.3.4 and opening3.7; PDF13/16/24 viewed','pretraining-objectives':'3.1.4 target factorization and3.3.4 span construction; PDF13/24 viewed','next-token-prediction':'3.1.2 teacher forcing and packing; only packing description, not implementation'}[topic]
  row['positions-t5-jmlr2020']='Identical historical Source object preserved; additional current reading: '+sections+'. Scope recorded in source-evidence-012i.md; no benchmark reproduction.'
 if 'contextual-bert-2019-scoped' in ids:row['contextual-bert-2019-scoped']='Identical historical Source object preserved; additionally read section3.1 selection/corruption and NSP. '+('Section5.1/Table5 and PDF8 visually checked; qualitative attribution only. ' if topic=='bert' else '')+'No BERT training or benchmark claims.'
 locators[topic]=row
s=(R/'scripts/publish-position-models-012h.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$','TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('012h','012i'),('==87','==85'),('==36','==42'),('test_position_models_figures','test_pretraining_figures'),('test_position_models_figure_bindings','test_pretraining_figure_bindings'),('render-position-models-examples.py','render-pretraining-examples.py'),('len(rows)==8 and len(seen)==10','len(rows)==4 and len(seen)==8'),("reused=={'attention-original-v5','contextual-bert-2019-scoped'}","reused=={'contextual-bert-2019-scoped','positions-t5-jmlr2020','architectures-roberta-v1','architectures-gpt2-report2019'}"),('and36 responsive','and42 responsive'),('twelve final Chinese','fourteen final Chinese'),('Initial text-coordinate precision assertion and visual-label refinements preserved.','Initial English mobile-heading clipping and corrections preserved.'),('与36响应式','与42响应式'),('实看12张','实看14张'),('初版文本坐标精度断言和视觉标签修订保留','初版英文手机标题越界与修正保留'),('Registered six topics and eight new sources; reused two','Registered seven topics and four new sources; reused four')]:s=s.replace(a,b)
s=s.replace("'render-pretraining-examples.py','render-codecs", "'render-pretraining-examples.py','render-position-models-examples.py','render-codecs")
write('scripts/publish-pretraining-012i.py',s)
s=(R/'scripts/validate-position-models-stage.py').read_text()
for a,b in [('012h','012i'),('publish-position-models','publish-pretraining'),('test_position_models_figures','test_pretraining_figures'),('test_position_models_figure_bindings','test_pretraining_figure_bindings'),('render-position-models-examples.py','render-pretraining-examples.py')]:s=s.replace(a,b)
s=s.replace("'render-pretraining-examples.py','render-codecs", "'render-pretraining-examples.py','render-position-models-examples.py','render-codecs")
write('scripts/validate-pretraining-stage.py',s)
print('Seven formal suites and15 production figure checks:99 expected. No production change.')
