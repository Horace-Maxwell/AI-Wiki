"""Assemble six formal candidate suites and a guarded 012g publisher once."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';settings=json.loads((P/'settings-012g.json').read_text());topics=tuple(settings)
def write(path,s):
 with (R/path).open('x') as f:f.write(s)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
helper=node('editorial/pending-012/preflight-012g/test_prototypes.py','fd');count=15
for (topic,data),alias in zip(settings.items(),['v','a','e','s','r','m']):
 lines=len((P/f"preflight-012g/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012g/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==106,count
write('tests/test_generation_evaluation_figure_bindings_ml_articles.py','''"""Fifteen geometry/numeric checks execute production MDX without fallback."""
class ProductionGenerationEvaluationFigureChecks(__import__('test_generation_evaluation_figures').GenerationEvaluationFigureChecks):
    production=True
''')
methods={
'video-generation':'Single AI author checked Video Diffusion v1 section3/opening3.1, FVD v1 section2/I3D discussion and fixed FVD preprocessing code. Six paired equations and four explained exercises; original five-cell four-frame count fits, exhaustive625 sequences, coherence masses, clip NLL and reversal scope. No video diffusion training or FVD network execution.',
'multimodal-alignment':'Single AI author checked ImageBind selected sections3.1-3.3/frozen encoders, reused unchanged CLIP source and checked fixed modality postprocessors. Six paired equations and four explained exercises; original orthogonal Procrustes derivation, trace optimum, rotations/reflections, pairing errors and rank-deficient unseen directions. No ImageBind training or universal emergent-transfer theorem.',
'generative-evaluation':'Single AI author checked TTUR v1 Performance Measure/equation8, PRD sections3.2-3.4/opening4 and fixed FID matrix-square-root code. Six paired equations and four explained exercises; exact finite PRD, common-component witnesses, TV duality, PSD Gaussian distance and disjoint-support moment collision. Supplied synthetic features, not image FID or metric benchmark reproduction.',
'synthetic-data-generation':'Single AI author checked CTGAN v2 sections4.2-4.3, Self-Instruct selected sections2.1-2.3/opening3.3 and fixed sampler/filter code. Six paired equations and four explained exercises; original100-row binary joint model, conditional prior changes,4096-row generated training sets and independent10000-row target tests. Actual independent-sample accuracy0.74 retained versus0.5 population rule; no CTGAN/LLM training or privacy guarantee.',
'generative-memorization':'Single AI author checked Secret Sharer artificial-canary setup/section4.2/opening4.3 and Diffusion Extraction v1 section4.1/opening4.2. Six paired equations and four explained exercises; original64-symbol count intervention, inclusive tie rank, exposure, hit probability, greedy counterexample and declared toy RMS near-match rates. No real secrets, neural-model attack or general privacy claim.',
'multihead-attention':'Single AI author checked Attention v5 sections3.2.1-3.2.3, compared v1 formula and read fixed Annotated Transformer attention/head layout. Seven paired equations and four explained exercises; original64-weight two-head training, all parameter finite differences, causal masking, head/token symmetry, teacher probabilities and restricted mean-readout baseline. Synthetic teacher targets, not translation training or universal single-head inferiority.'}
cn=[
'核625序列穷举、.016/.25/1连贯质量、自然对数每片段NLL和方向倒放；单帧相同不代表联合相同，非FVD计算。',
'核SVD迹上界、反射/旋转、共同坐标不变、错误配对及未见方向歧义；零锚点损失不是普遍迁移保证。',
'核PRD独立手算/共同分量、TV恒等、PSD平方根与矩碰撞；两个单独最大值为1不等于可达(1,1)。',
'核联合/独立/条件混合、原先验与log先验、目标留出和TV界；保留实际.74，不把有限支持100%行匹配当记忆证据。',
'核含平局排名、空间大小、暴露度与命中概率、总体损失及贪心反例；人工指定canary，无真实个人数据或隐私保证。',
'核64权重全差分、各头独立softmax、输出投影、因果隔离及一致头置换；均值基线只是受限对照。']
s=(R/'scripts/publish-multimodal-012f.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
for a,b in [('012f','012g'),('==92','==94'),('==104','==106'),('render-multimodal-examples','render-generation-evaluation-examples'),('test_multimodal_figures','test_generation_evaluation_figures'),('test_multimodal_figure_bindings','test_generation_evaluation_figure_bindings'),('len(rows)==17 and len(seen)==18', 'len(rows)==16 and len(seen)==17'),('generation-ldm-v2','multimodal-clip-icml2021'),('Thirteen numeric/geometry','Fifteen numeric/geometry'),('13数值/几何','15数值/几何'),('English spacing correction and initial test-mixin discovery error preserved.','Initial label polish and English mobile-title clipping correction preserved.'),('英文空格修正和初始测试混入发现错误保留','初版文案整理和英文手机标题越界修正保留'),('seventeen new sources','sixteen new sources')]:s=s.replace(a,b)
write('scripts/publish-generation-evaluation-012g.py',s)
s=(R/'scripts/validate-multimodal-stage.py').read_text()
for a,b in [('012f','012g'),('publish-multimodal-012g','publish-generation-evaluation-012g'),('test_multimodal_figures','test_generation_evaluation_figures'),('test_multimodal_figure_bindings','test_generation_evaluation_figure_bindings'),('render-multimodal-examples','render-generation-evaluation-examples'),('==104','==106'),("'formalTests':104","'formalTests':106"),(';104 tests',';106 tests')]:s=s.replace(a,b)
write('scripts/validate-generation-evaluation-stage.py',s)
print('Six formal suites and fifteen production figure checks prepared;106 expected. No production writes.')
