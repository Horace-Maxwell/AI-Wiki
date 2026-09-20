"""One-shot 012e formal test/candidate tool assembly. Never writes production."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';settings=json.loads((P/'settings-012e.json').read_text());topics=tuple(settings)
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();item=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,item)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
helper=node('editorial/pending-012/preflight-012e/test_prototypes.py','fd');count=11
aliases=['c','l','d','f','r','m']
for (topic,data),alias in zip(settings.items(),aliases):
 lines=len((P/f"preflight-012e/{data['module']}.py").read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={topic!r};FORMULAS={data['formulas']};CODE_LINES={lines};name={data['module']!r}",head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012e/test_prototypes.py',data['testClass']);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==99,count
write('tests/test_generation_path_figure_bindings_ml_articles.py','''"""Eleven figure checks execute production MDX without preflight fallback."""
class ProductionGenerationPathFigureChecks(__import__('test_generation_path_figures').GenerationPathFigureChecks):
    production=True
''')
methods={
'classifier-free-guidance':'Single AI author checked CFG selected section3 and algorithms1/2, plus fixed CompVis DDIM guidance code. Six paired equations and four explained exercises; original exact two-Gaussian fixed-time density tilt, Bayes score identity, normalized moments, quadrature and scale convention. Not a learned null-condition network or proof of complete guided sampler marginals.',
'latent-diffusion':'Single AI author checked LDM v2 sections3.1-3.3 and fixed CompVis stage/scaling/cross-attention code. Six paired equations and four explained exercises; original population PCA codec and exact Gaussian latent reverse chain, rank error, scalar normalization, inverse-scale omission and attention dimensions. No perceptual autoencoder or image benchmark training.',
'diffusion-transformers':'Single AI author checked DiT v2 selected preliminaries/section3.2 and fixed author models.py. Six paired equations and four explained exercises; original frozen single-head block and16 trained readout weights, all gradients, independent least-squares prediction, zero gates, patch/token complexity and interleaved channels. The second output channel is a zero control, not a learned variance.',
'flow-matching':'Single AI author checked Flow Matching v2 selected sections3-4/theorems1-3 and fixed later-maintained affine path/scheduler code. Eight paired equations and four explained exercises;34-parameter Gaussian population regression, all gradients, conditional-variance loss gap, independent least squares, RK4 and interpolation-error floor. Positive residual endpoint noise and zero-floor library path distinguished; no image or general optimal-transport reproduction.',
'rectified-flow':'Single AI author checked Rectified Flow v1 section2.1 and selected section3 definitions/theorems, plus fixed author loss and epsilon-shift Euler code. Seven paired equations and four explained exercises; analytic Gaussian marginal flow, independent weighted regression, coupling costs, Euler collapse and exact-pair reflow. One-step exactness restricted to this construction; not a neural reflow or global optimality claim.',
'consistency-models':'Single AI author checked Consistency Models v1 selected sections2-5/algorithms1-3 and fixed author boundary/teacher/target code. Eight paired equations and four explained exercises;16-parameter affine student, held-target gradients, EMA, exact/Euler teacher bias, positive epsilon endpoint, multistep noise and prior mismatch. No consistency-training theorem replication or image benchmark.'}
cn=[
'核固定时间密度、Bayes隐式分类器、积分矩、s=w+1及正负条件；不把各时刻倾斜当成完整反向过程保证。',
'核总体PCA丢失方差、缩放不等于白化、逆缩放、精确潜高斯链采样和注意力尺寸；不冒充感知编解码器。',
'核16参数差分、最小二乘读出、门控恒等、patch逆排列与逐像素通道交错；零第二通道不是学得方差。',
'核34参数差分、条件方差常数、独立最小二乘、正终端噪声、RK4收敛及时间插值误差；区分条件OT与边缘最优运输。',
'核独立回归、连续边缘、耦合平方成本、Euler一步方差塌缩和精确配对reflow；一步精确只限本高斯构造。',
'核16参数停止目标梯度、EMA、精确/Euler教师偏差、epsilon边界和先验不匹配；零配对损失不代表正确分布。']
checks={t:[dict(en=methods[t],zh=z)] for t,z in zip(topics,cn)}
s=(R/'scripts/publish-diffusion-012d.py').read_text()
a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\n'+s[b:]
s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics), s, count=1, flags=re.M);assert n==1
s=s.replace('012d','012e').replace('==83','==87').replace('==24','==36').replace('==10','==15').replace('==91','==99')
s=s.replace('render-diffusion-examples.py','render-generation-paths-examples.py').replace('test_diffusion_figures.py','test_generation_path_figures.py').replace('test_diffusion_figure_bindings_ml_articles.py','test_generation_path_figure_bindings_ml_articles.py')
s=s.replace("'check-literal-mdx.mjs')", "'check-literal-mdx.mjs','check-static-object-keys.mjs')")
s=s.replace('Four computed SVG variants per topic. Fifteen numeric/geometry tests and24 responsive cases passed; eight final Chinese-mobile/English-desktop screenshots actually inspected. Axis and evidence corrections retained. Full article-page acceptance recorded separately.','Four computed SVG variants per topic. Eleven numeric/geometry tests and36 responsive cases passed; twelve final Chinese-mobile/English-desktop screenshots actually inspected. Mobile-title and cost-axis corrections preserved. Full article acceptance recorded separately.')
s=s.replace('每题四张计算SVG；15数值/几何与24响应式组合通过，实看8张最终中文手机/英文桌面图。轴标及证据修订保留；完整文章页面验收另记。','每题四张计算SVG；11数值/几何与36响应式组合通过，实看12张最终中文手机/英文桌面图。手机标题及成本轴纠错保留；完整页面验收另记。')
s=s.replace('Registered four topics and ten deduplicated sources','Registered six topics and fifteen deduplicated sources')
# Guard collision-prone registration at preparation, not just at runtime validation.
needle="    for path in new:assert not path.exists(),('Refusing overwrite',path)"
replacement="""    # Reject existing literal prerequisite entries before generating duplicate keys.
    for topic in TOPICS:
        assert not re.search(r'^\\s*(?:'+re.escape(topic)+r'|[\\\"\\\']'+re.escape(topic)+r'[\\\"\\\'])\\s*:', original, re.M), ('Existing relationship requires an explicit merge',topic)
"""+needle
assert needle in s;s=s.replace(needle,replacement)
write('scripts/publish-generation-paths-012e.py',s)
s=(R/'scripts/validate-diffusion-stage.py').read_text().replace('012d','012e').replace('publish-diffusion-012e.py','publish-generation-paths-012e.py').replace('render-diffusion-examples.py','render-generation-paths-examples.py').replace('test_diffusion_figure_bindings_ml_articles','test_generation_path_figure_bindings_ml_articles').replace('test_diffusion_figures.py','test_generation_path_figures.py').replace('==91','==99').replace("'formalTests':91","'formalTests':99").replace(';91 tests',';99 tests')
s=s.replace("commands=[[str(R/", "commands=[['node','scripts/check-static-object-keys.mjs','src/data/relationships.ts','src/data/checks.ts','src/data/sources.ts'],[str(R/")
s=s.replace("'check-literal-mdx.mjs']]", "'check-literal-mdx.mjs','check-static-object-keys.mjs']]")
write('scripts/validate-generation-path-stage.py',s)
print('Prepared six standalone formal suites,11 figure checks, publisher and stage validator; expected99 tests.')
