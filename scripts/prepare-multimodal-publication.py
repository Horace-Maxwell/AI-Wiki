"""Assemble six formal candidate suites and a guarded 012f publisher once."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';settings=json.loads((P/'settings-012f.json').read_text());topics=tuple(settings)
def write(path,s):
 with (R/path).open('x') as f:f.write(s)
def node(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(s,n)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
helper=node('editorial/pending-012/preflight-012f/test_prototypes.py','fd');count=13
for (topic,data),alias in zip(settings.items(),['c','f','v','t','e','n']):
 lines=len((P/f"preflight-012f/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012f/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==104,count
write('tests/test_multimodal_figure_bindings_ml_articles.py','''"""Thirteen geometry/numeric checks execute production MDX without fallback."""
class ProductionMultimodalFigureChecks(__import__('test_multimodal_figures').MultimodalFigureChecks):
    production=True
''')
methods={
'clip':'Single AI author checked ICML2021 sections2.2-2.3/Figure3 and fixed OpenAI normalization/logit-scale code. Six paired equations and four explained exercises; original nine-parameter two-tower training, all gradients, joint permutation, normalized tangent gradients, duplicate-pair loss and candidate-dependent probabilities. Synthetic geometry, not natural-image accuracy or calibrated truth.',
'multimodal-fusion':'Single AI author checked TFN section4.2/Figure4 and Ngiam2011 selected availability/shared-representation discussion. Six paired equations and four explained exercises; original balanced product regression, tensor dimensions, missingness, broken alignment and covariance-aware fusion with independent closed-form/grid checks. A linear-concatenation failure is not a limitation of all nonlinear fusion.',
'vision-language-models':'Single AI author checked BLIP2 sections3.1-3.3 and LLaVA v1 sections4.1-4.2 plus fixed bridge/masking code. Six paired equations and four explained exercises; original four-parameter bridge with frozen positional pooling and binary heads, all gradients, three attention masks, ignored targets and enumerated mean-pooling information bound. No LLM or Q-Former training.',
'text-to-image':'Single AI author checked DALL-E2021 selected section2/2.1/2.2 and best-of512 caption; reused the unchanged LDM v2 source and previously read method sections. Seven paired equations and four explained exercises; original eight-image exact autoregressive oracle, chain rule, impossible prefixes, seeded sampling, pixel-marginal failure and independently enumerated candidate selection. Three labels are not natural-language understanding or neural image training.',
'image-editing-models':'Single AI author checked SDEdit v1/v2 selected method and v2 Algorithm1, IP2P v1 section3 and fixed author guidance/mask code. Seven paired equations and four explained exercises; original Gaussian posterior moments, positive variance steps, Euler variance convergence, zero-noise infinite KL, post-compositing mask and two-scale guidance. Printed SDEdit variance-order inconsistency explicitly distinguished from the algorithm; no perceptual realism benchmark.',
'controlnet':'Single AI author checked ControlNet v1 selected section3.1-3.2/equations1-8 and fixed cldm.py freeze/residual code. Seven paired equations and four explained exercises; original sixteen-parameter two-channel block, all gradients, identity initialization, gate sequence, frozen base, balanced-batch cancellation and zero-hint versus disabled branch. No U-Net reproduction or universal nonzero-first-gradient claim.'}
cn=[
'核9参数差分、归一化切向梯度、双向交叉熵、重复配对和候选集概率；合成留出几何不代表自然图像性能或校准。',
'核平衡乘积回归、张量维数、缺失/错配及相关传感器最优方差；线性拼接反例不能推广到所有非线性融合。',
'核4参数差分、冻结二元头、三种注意力遮罩、忽略标签及枚举得到的均值池化信息上界；不是LLM训练。',
'核八图精确分布、链式概率、不可达前缀、采样、独立像素失败及择优预算；三标签查表不是自然语言模型。',
'核Gaussian精确后验、正方差步长、Euler误差、零噪声无限KL、后合成掩码与双引导；注明SDEdit印刷式和算法差异。',
'核16参数差分、零投影梯度开启、冻结底座、整批抵消和零提示不等于禁用；不复现U-Net或承诺首步必非零。']
s=(R/'scripts/publish-generation-paths-012e.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr({t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)})+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
s=s.replace('012e','012f').replace('==87','==92').replace('==99','==104').replace('import argparse,ast,hashlib,json,re,types,shutil','import argparse,ast,hashlib,json,re,types,shutil,subprocess')
for a,b in [('render-generation-paths-examples','render-multimodal-examples'),('test_generation_path_figures','test_multimodal_figures'),('test_generation_path_figure_bindings','test_multimodal_figure_bindings')]:s=s.replace(a,b)
s=s.replace("ROOT/'tests/test_multimodal_figures.py',", "ROOT/'tests/test_multimodal_figures.py',ROOT/'tests/computed_figure_checks.py',")
s=s.replace('Eleven numeric/geometry tests and36','Thirteen numeric/geometry tests and36').replace('Mobile-title and cost-axis corrections preserved.','English spacing correction and initial test-mixin discovery error preserved.').replace('11数值/几何','13数值/几何').replace('手机标题及成本轴纠错保留','英文空格修正和初始测试混入发现错误保留')
needle="    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen={}"
s=s.replace(needle,needle+'''\n    existing={x['id']:x for x in json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=ROOT,text=True))}
    reused=set()''')
old='''            assert not re.search(r"['\\\"]"+re.escape(s['id'])+r"['\\\"]",original),s['id']
            seen[s['id']]=s;values='''
assert old in s
s=s.replace(old,'''            seen[s['id']]=s
            if s['id'] in existing:
                assert existing[s['id']]==s,('Existing source differs',s['id'])
                reused.add(s['id']);continue
            values=''')
s=s.replace('assert len(rows)==15',"assert len(rows)==17 and len(seen)==18 and reused=={'generation-ldm-v2'}")
s=s.replace('Registered six topics and fifteen deduplicated sources','Registered six topics and seventeen new sources; reused one unchanged existing source')
write('scripts/publish-multimodal-012f.py',s)
s=(R/'scripts/validate-generation-path-stage.py').read_text().replace('012e','012f').replace('publish-generation-paths-012f','publish-multimodal-012f').replace('test_generation_path_figure_bindings','test_multimodal_figure_bindings').replace('test_generation_path_figures','test_multimodal_figures').replace('render-generation-paths-examples','render-multimodal-examples').replace('==99','==104').replace("'formalTests':99","'formalTests':104").replace(';99 tests',';104 tests')
s=s.replace("[R/'tests/test_multimodal_figures.py']", "[R/'tests/test_multimodal_figures.py',R/'tests/computed_figure_checks.py']")
write('scripts/validate-multimodal-stage.py',s)
print('Six formal suites, thirteen production figure checks and exact-source-reuse publisher prepared; expected104 tests.')
