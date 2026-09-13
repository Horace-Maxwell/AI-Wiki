"""Prepare 012b formal suites and a fresh publisher; never modify prior publishers."""
from pathlib import Path
import ast
import re

R = Path(__file__).resolve().parents[1]
TOPICS = ('vqvae', 'gans', 'gan-training', 'wgan')


def write(path, text):
    with (R/path).open('x') as out:
        out.write(text)


def node(path, name):
    text = (R/path).read_text()
    item = next(x for x in ast.parse(text).body if isinstance(x, (ast.ClassDef, ast.FunctionDef)) and x.name == name)
    return ast.get_source_segment(text, item)


def adapt(path):
    text = (R/path).read_text()
    text = re.sub(r'^TOPICS=.*$', 'TOPICS='+repr(TOPICS), text, flags=re.M)
    return text.replace('012a', '012b').replace('variational', 'vqgan')


head = (R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication = node('tests/test_generative_models_ml_articles.py', 'PublicationChecks')
publication = publication.replace("'**Answer:**' if locale=='en'", "'<strong>Answer:</strong>' if locale=='en'")
examples = node('scripts/check-vqgan-drafts.py', 'ArticleCalculations')
helper = node('editorial/pending-012/preflight-012b/test_prototypes.py', 'finite_difference')
formal_count = 16
for topic, name, classname, alias in [('vqvae', 'vqvae', 'VQVAE', 'v'), ('gans', 'gan', 'GAN', 'g'),
                                     ('gan-training', 'gan_training', 'Training', 't'), ('wgan', 'wgan', 'Wasserstein', 'w')]:
    lines = len((R/f'editorial/pending-012/preflight-012b/{name}.py').read_text().splitlines())
    h = re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",
               f'TOPIC={topic!r};FORMULAS=7;CODE_LINES={lines};name={name!r}', head).replace('pending-011', 'pending-012')
    assert 'TOPIC='+repr(topic) in h
    algorithm = node('editorial/pending-012/preflight-012b/test_prototypes.py', classname)
    if classname == 'Training':
        algorithm = algorithm.replace('m = t.update_matrix', 'matrix = t.update_matrix').replace('np.linalg.det(m)', 'np.linalg.det(matrix)').replace('np.linalg.eigvals(m)', 'np.linalg.eigvals(matrix)')
    algorithm = re.sub(r'\b'+alias+r'\.', 'm.', algorithm)
    text = h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
    formal_count += sum(x.name.startswith('test_') for c in ast.parse(text).body if isinstance(c, ast.ClassDef)
                        for x in c.body if isinstance(x, ast.FunctionDef))
    write(f'tests/test_{topic.replace("-", "_")}_ml_articles.py', text)
assert formal_count == 116, formal_count
write('tests/test_vqgan_figure_bindings_ml_articles.py', '''"""Sixteen figure checks execute actual production MDX without fallback."""
class ProductionVQGANFigureChecks(__import__('test_vqgan_figures').VQGANFigureChecks):
    production=True
''')
methods = {
    'vqvae': 'Single AI author checked VQ-VAE v2 selected method sections and fixed Sonnet quantizer/example loss. Seven paired equations, four explained exercises and a seven-parameter original scalar model. All surrogate gradients checked, with a separate true-hard-derivative counterexample; no image benchmark or EMA reproduction.',
    'gans': 'Single AI author checked original GAN v1 objective, ideal discriminator/JS and conditional convergence, alongside selected Mescheder2018 limits. Seven paired equations, four exercises, finite-distribution checks and an original five-parameter continuous GAN. All player gradients checked; quadrature is approximate, not image training.',
    'gan-training': 'Single AI author checked original GAN v1 non-saturating objective/collapse discussion and Mescheder2018 Dirac rotation/zero-centered penalties. Seven paired equations and four explained exercises; exact bilinear dynamics and separate finite-mode diagnostics. No universal neural convergence guarantee.',
    'wgan': 'Single AI author checked WGAN v3 selected transport/dual/clipping sections, WGAN-GP v1 method and fixed author code. Seven paired equations, four explained exercises; original finite one-dimensional transport/dual certificate, linear soft-penalty counterexample and actual lagging-critic updates. No high-dimensional exact solver or image benchmark.'}
checks = {
    'vqvae': [{'en': 'Checked all7 gradients against the anchored ST surrogate, hard encoder derivative zero away from boundaries, codebook scatter, commitment routing,400 updates, code entropy and prior mismatch. Positive minimization convention clarified against printed Equation3 and implementation.', 'zh': '核对全部7参数锚点ST替代梯度、硬量化边界外编码器导数为零、码本累加与commitment路由、400次更新、码熵与先验差异。对照印刷式3与实现说明正损失最小化约定。'}],
    'gans': [{'en': 'Checked finite-support optimal D/JS with zeros, all3 D and2 G gradients for fixed other player,32/64-point quadrature agreement at tested parameters,2000 rounds and mean/variance. Constant untrained D=.5 is explicitly not proof of distribution equality.', 'zh': '核对含零质量的有限最优D/JS、固定另一玩家时D全部3参数及G全部2参数梯度、指定参数32/64点求积对照、2000轮及均值方差。明确未训练常数D=.5不能证明分布相同。'}],
    'gan-training': [{'en': 'Checked matrix powers, simultaneous radius growth, alternating conserved Q, damped eigenvalues and step-size failures; stable logit derivatives; frozen-D mode concentration, valid mass versus coverage and analytic rare-mode miss probability.', 'zh': '核对矩阵幂、同时更新半径增长、交替守恒Q、阻尼特征值与步长失效、稳定logit导数、冻结D下模式集中、有效质量与覆盖差别及解析稀有模式漏检率。'}],
    'wgan': [{'en': 'Checked monotone coupling marginals/cost against independent CDF and dual calculations, global piecewise-linear Lipschitz certificate, equal-mean critic-capacity counterexample, soft penalty slope/gap and projected finite critic updates with negative lagging gap.', 'zh': '核对单调耦合边缘/成本与独立CDF及对偶、分段线性全局Lipschitz证书、同均值critic能力反例、软罚斜率/差值和投影有限critic更新中的负滞后差值。'}]}
text = adapt('scripts/publish-variational-012a.py')
a, b = text.index('METHODS='), text.index('\ndef sha')
text = text[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\n'+text[b:]
text = text.replace("evidence['totalTests']==103", "evidence['totalTests']==108")
text = text.replace('assert len(rows)==6', 'assert len(rows)==8')
text = text.replace("acceptance['formalTests']==111", "acceptance['formalTests']==116")
a = text.index("'checks':CHECKS[topic]+"); b = text.index("\n            'files':", a)
figure_check = {'en': 'Four computed SVGs bind each actual bilingual program. Group passed16 numerical/geometry checks and24 isolated responsive cases at390/768/1536 with four fallback fonts. Eight final representative screenshots actually viewed. Added VQ numeric labels and equal-unit phase axes with preserved originals; data unchanged. Full article-page acceptance is separate, not independent human review.',
                'zh': '每题四张计算SVG绑定真实双语程序。组内16项数值/几何与390/768/1536共24响应式组合及四字体通过，实际查看8张最终代表截图。补VQ数字标签、相图等单位轴并保留原件，数值未改。完整文章页验收另记，不称独立人工审校。'}
text = text[:a]+"'checks':CHECKS[topic]+["+repr(figure_check)+"],"+text[b:]
text = text.replace('four topics and six deduplicated sources', 'four topics and eight deduplicated sources')
write('scripts/publish-vqgan-012b.py', text)
text = adapt('scripts/validate-variational-stage.py')
text = text.replace('r.testsRun==111', 'r.testsRun==116').replace("'formalTests':111", "'formalTests':116").replace(';111 tests', ';116 tests')
write('scripts/validate-vqgan-stage.py', text)
print('Prepared 116 expected formal checks and an isolated-stage publisher; not yet executed or frozen.')
