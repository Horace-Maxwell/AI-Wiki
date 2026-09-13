"""Prepare 012a formal tests and publication tools once; preserve all earlier publishers."""
from pathlib import Path
import ast,re
R=Path(__file__).resolve().parents[1]
TOPICS=('pixelcnn','variational-autoencoders','elbo','reparameterization')
def write(path,s):
    with (R/path).open('x') as f:f.write(s)
def node(path,name):
    s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name)
    return ast.get_source_segment(s,n)
def adapt(path):
    s=(R/path).read_text().replace('011o','012a').replace('pending-011','pending-012')
    s=s.replace("TOPICS=('generative-models','autoregressive-models')",'TOPICS='+repr(TOPICS))
    for a,b in [('render-generative-examples.py','render-variational-examples.py'),('test_generative_figures.py','test_variational_figures.py'),('test_generative_figure_bindings_ml_articles','test_variational_figure_bindings_ml_articles'),('publish-generative-012a.py','publish-variational-012a.py')]:s=s.replace(a,b)
    return s
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks')
examples=node('scripts/check-variational-drafts.py','ArticleCalculations')
helper=node('editorial/pending-012/preflight-012a/test_prototypes.py','differences')
formal_count=15
for topic,name,classname,alias,formulas in [('pixelcnn','pixelcnn','PixelCNN','p',9),('variational-autoencoders','vae','VAE','v',9),('elbo','elbo','ELBO','e',10),('reparameterization','reparameterization','Reparameterization','r',9)]:
    lines=len((R/f'editorial/pending-012/preflight-012a/{name}.py').read_text().splitlines())
    h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f'TOPIC={topic!r};FORMULAS={formulas};CODE_LINES={lines};name={name!r}',head).replace('pending-011','pending-012')
    assert 'TOPIC='+repr(topic) in h
    algorithm=node('editorial/pending-012/preflight-012a/test_prototypes.py',classname)
    algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
    text=h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
    formal_count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
    write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert formal_count==111,formal_count
write('tests/test_variational_figure_bindings_ml_articles.py','''"""Fifteen figure checks execute actual production MDX with no fallback."""
class ProductionVariationalFigureChecks(__import__('test_variational_figures').VariationalFigureChecks):
    production=True
''')
methods={
'pixelcnn':'Single AI author checked scoped PixelRNN2016 masks, Conditional PixelCNN v2 gates/blind spots and fixed PixelCNN++ stack code. Nine paired equations and four explained exercises; original binary two-layer model, all61 stored gradients,64-state normalization and causal flips. Not RGB, gated or PixelCNN++ replication.',
'variational-autoencoders':'Single AI author checked AEVB v11 method sections, Rezende v1 Gaussian transforms and fixed PyTorch VAE code. Nine paired equations and four explained exercises; six-parameter Gaussian VAE with exact quadratic quadrature, full gradients, true marginal/posterior and a sampled-bound counterexample. No image benchmark replication.',
'elbo':'Single AI author checked AEVB v11 posterior-KL identity and estimator sections plus Rezende v1 bound opening. Ten paired equations and four explained exercises; exact discrete and Gaussian gaps, support restrictions, impossible events and finite-sample bound violations. Fixed-q derivative conditions stated.',
'reparameterization':'Single AI author checked AEVB v11 location-scale construction and Rezende v1 coordinate transforms. Nine paired equations and four explained exercises; exact Gaussian gradient means/variances, constant and same-batch baselines, common-noise differences and Bernoulli threshold failure. No universal variance advantage claimed.'}
checks={
'pixelcnn':[{'en':'Verified all61 stored gradients including26 masked slots, independent scalar convolutions,64-state target/model normalization, exhaustive single-bit causal flips,400-step population training and the(3,4) blind spot from(4,1).','zh':'核验61存储梯度含26被掩槽、独立标量卷积、64状态目标/模型归一化、穷举逐位因果翻转、400步总体训练及从(4,1)看不到(3,4)的盲区。'}],
'variational-autoencoders':[{'en':'Verified all6 parameter gradients for exact two-node integration and fixed Gaussian noise, independent analytic objective, posterior KL identity,1200 updates, mean scaling and sampled negative ELBO below true NLL.','zh':'核验双节点精确积分与固定正态噪声下全部6参数梯度、独立解析目标、后验KL恒等式、1200次更新、均值尺度及采样负ELBO低于真实NLL的反例。'}],
'elbo':[{'en':'Verified hand-computed discrete bounds and zero/missing support,24-point Gaussian integration, posterior-gap parameter grids, sample-average counterexamples and variance-mismatch exercise answers.','zh':'核验离散界手算、零/缺失支持、24点高斯积分、后验差距参数网格、采样均值反例和方差不匹配习题答案。'}],
'reparameterization':[{'en':'Verified Gaussian polynomial moments against16-point quadrature, path/score/constant-baseline means and variances, common-noise differences, and exhaustive Bernoulli same-batch baseline bias of one half.','zh':'核验高斯多项式矩与16点积分、路径/得分/常数基线均值和方差、共同噪声差分及穷举Bernoulli同批基线缩为一半的偏差。'}]}
s=adapt('scripts/publish-generative-011o.py');a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\n'+s[b:]
s=s.replace("evidence['totalTests']==55","evidence['totalTests']==103").replace("len(browser['results'])==12","len(browser['results'])==24").replace('assert len(rows)==10','assert len(rows)==6').replace("acceptance['formalTests']==59",f"acceptance['formalTests']=={formal_count}")
s=s.replace("same(module.demo(),snapshot['result'])","same(json.loads(json.dumps(module.demo(),allow_nan=False)),snapshot['result'])")
start=s.index("'checks':CHECKS[topic]+");end=s.index("\n            'files':",start)
s=s[:start]+"'checks':CHECKS[topic]+["+repr({'en':'Four computed SVGs per topic bind the exact bilingual MDX. The four-topic group passed15 numeric/geometry checks and24 isolated language/width cases with four fallback fonts; eight representative screenshots were actually inspected. VAE heading changed from draw to estimate; original figures preserved, data unchanged. Literal-prose AST checked before freezing. Full article-page acceptance is separate; no independent human review.','zh':'每题四张计算SVG绑定真实双语MDX；四题组15项数值/几何和24组语言/宽度及四字体检查通过，实际查看8张代表截图。VAE标题draw改estimate，原图保留、数据不变。冻结前检查普通正文AST；完整文章页面验收另记，不称独立人工审校。'})+"],"+s[end:]
s=s.replace('Registered two topics and ten deduplicated sources','Registered four topics and six deduplicated sources')
write('scripts/publish-variational-012a.py',s)
s=adapt('scripts/validate-generative-stage.py').replace('r.testsRun==59',f'r.testsRun=={formal_count}').replace("'formalTests':59",f"'formalTests':{formal_count}").replace(';59 tests',';111 tests')
write('scripts/validate-variational-stage.py',s)
print(f'Prepared four formal article suites, figure bindings and publisher; expected discovery count {formal_count}. No execution or freezing yet.')
