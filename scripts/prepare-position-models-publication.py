"""One-shot012h formal suites and guarded candidate publication tools."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';settings=json.loads((P/'settings-012h.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as out:out.write(text)
def node(path,name):
 text=(R/path).read_text();n=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
helper=node('editorial/pending-012/preflight-012h/test_prototypes.py','fd');count=15
for (topic,data),alias in zip(settings.items(),['c','p','r','s','e','d']):
 lines=len((P/f"preflight-012h/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012h/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+helper+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==99,count
write('tests/test_position_models_figure_bindings_ml_articles.py','''"""Fifteen independent geometry/numeric checks execute production MDX."""
class ProductionPositionModelsFigureChecks(__import__('test_position_models_figures').PositionModelsFigureChecks):
    production=True
''')
methods={
'causal-masking':'Single AI author checked Attention v5 sections3.1/3.2.3 and fixed GPT-2 mask/cache code. Six paired equations and four explained exercises; original allowed-key probability calculation, shifted residual counterexample, multilayer future isolation, padding and absolute rectangular masks. No language training or real-world causality claim.',
'positional-encoding':'Single AI author additionally read Attention v5 section3.5/PDF6, Shaw selected method sections and fixed BERT position-table code. Six paired equations and four explained exercises; sinusoidal shifts, row/column conventions, content cross terms, conditional permutation symmetry and minimum-norm readout extrapolation failure. Defined coordinates do not guarantee language generalization.',
'rotary-embeddings':'Single AI author read RoFormer v5 sections3.1-3.2.2/3.4.3 and fixed author README pseudo-code; PDF5/8 viewed. Six paired equations and four exercises; norm and relative rotation identities, adjacent coordinate layout, absolute cache offsets and a nonmonotonic cosine counterexample. No universal score-decay theorem or extended-context benchmark.',
'relative-position':'Single AI author read Shaw sections2.1-3.3/PDF2/3 and T5 section2.1/PDF5. Six paired equations and four explained exercises; signed key-minus-query offsets, clipping, key/value separation, query-dependent terms and scalar-bias alternative. Fixed vector tables, not T5 bucket reproduction or translation training.',
'encoder-only-models':'Single AI author read BERT architecture/input/MLM sections, RoBERTa selected objective/input-format comparisons and fixed BERT key-padding implementation. Six paired equations and four explained exercises; two readout parameters gradient-checked, fixed-attention visibility experiment, conditional-entropy limits and incompatible use of a conditional product as a normalized joint. No full BERT training or held-out language result.',
'decoder-only-models':'Single AI author read GPT-2 report section2/2.3 and fixed model/cache source. Seven paired equations and four explained exercises; original19-parameter causal attention decoder, all parameter finite differences, shifted soft targets, entropy floor,16-sequence probability enumeration and chunked caches. No MLP/norm or natural-language training; a Markov table already solves the synthetic task.'}
cn=[
'核目标移位与mask独立、逐层未来隔离假设、全屏蔽报错、padding和缓存绝对位置；未移位残差仍可复制目标。',
'核正弦和角/内积/范数、PE列向量与输入行、无固定mask时置换等变；四位置拟合近零但外推MSE .516251。',
'核key减query相对旋转、配对布局与缓存偏移；单对余弦可随距离上升，不扩大Abel上界为普遍单调结论。',
'核符号/截断索引、标量11与3.5手算、value只保持当前层权重不变；不是T5分桶或所有远token分数相同。',
'核架构/目标/输入破坏/attention mask四者区别，二参数头梯度及条件熵；条件乘积质量1.64，归一后条件 .81/.82不是 .9。',
'核19参数全差分、移位输入、固定长度归一、真实非零拟合误差和分块缓存；不宣称attention必要或完整GPT复现。']
locators={
'causal-masking':{'attention-original-v5':'Reused identical Source object; additionally read v5 section3.1 shifted decoder inputs and section3.2.3 masking. Original cache and new reading scope recorded in source-evidence-012h.md.'},
'positional-encoding':{'attention-original-v5':'Reused identical Source object; additionally read v5 section3.5, including sine/cosine formula and extrapolation motivation; PDF6 actually viewed. Original source note and access date preserved.'},
'encoder-only-models':{'contextual-bert-2019-scoped':'Reused identical Source object and historical access date; this batch additionally read section3 architecture, input representations,3.1 and opening3.2; PDF4 actually viewed. No benchmark adoption.'}}
s=(R/'scripts/publish-generation-evaluation-012g.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\nSOURCE_LOCATORS='+repr(locators)+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('012g','012h'),('==94','==87'),('==106','==99'),('render-generation-evaluation-examples','render-position-models-examples'),('test_generation_evaluation_figures','test_position_models_figures'),('test_generation_evaluation_figure_bindings','test_position_models_figure_bindings'),('len(rows)==16 and len(seen)==17','len(rows)==8 and len(seen)==10'),("reused=={'multimodal-clip-icml2021'}","reused=={'attention-original-v5','contextual-bert-2019-scoped'}"),('sixteen new sources; reused one unchanged existing source','eight new sources; reused two unchanged existing sources'),('Initial label polish and English mobile-title clipping correction preserved.','Initial text-coordinate precision assertion and visual-label refinements preserved.'),('初版文案整理和英文手机标题越界修正保留','初版文本坐标精度断言和视觉标签修订保留')]:s=s.replace(a,b)
s=s.replace("'locator':s['note']['en']","'locator':SOURCE_LOCATORS.get(topic,{}).get(s['id'],s['note']['en'])")
write('scripts/publish-position-models-012h.py',s)
s=(R/'scripts/validate-generation-evaluation-stage.py').read_text()
for a,b in [('012g','012h'),('publish-generation-evaluation','publish-position-models'),('test_generation_evaluation_figures','test_position_models_figures'),('test_generation_evaluation_figure_bindings','test_position_models_figure_bindings'),('render-generation-evaluation-examples','render-position-models-examples'),('==106','==99'),("'formalTests':106","'formalTests':99"),(';106 tests',';99 tests')]:s=s.replace(a,b)
write('scripts/validate-position-models-stage.py',s)
print('Six formal suites and15 production figure checks prepared;99 expected. No production writes.')
