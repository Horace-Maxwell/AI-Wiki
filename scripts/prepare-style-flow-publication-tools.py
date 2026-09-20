"""One-shot preparation of 012c production-path tests and guarded publication tools."""
from pathlib import Path
import ast, re

R = Path(__file__).resolve().parents[1]
TOPICS = ('normalizing-flows', 'realnvp', 'stylegan')


def write(path, text):
    with (R/path).open('x') as f: f.write(text)


def node(path, name):
    text = (R/path).read_text()
    item = next(n for n in ast.parse(text).body if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == name)
    return ast.get_source_segment(text, item)


head = (R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication = node('tests/test_generative_models_ml_articles.py', 'PublicationChecks').replace("'**Answer:**' if locale=='en'", "'<strong>Answer:</strong>' if locale=='en'")
examples = node('scripts/check-style-flow-drafts.py', 'ArticleCalculations')
helper = node('editorial/pending-012/preflight-012c/test_prototypes.py', 'fd')
formal_count = 14
for topic, name, classname, alias, formulas in [('normalizing-flows','normalizing_flows','NormalizingFlows','n',8), ('realnvp','realnvp','RealNVP','r',7), ('stylegan','stylegan','StyledGenerator','s',8)]:
    lines = len((R/f'editorial/pending-012/preflight-012c/{name}.py').read_text().splitlines())
    h = re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'", f'TOPIC={topic!r};FORMULAS={formulas};CODE_LINES={lines};name={name!r}', head).replace('pending-011','pending-012')
    assert 'TOPIC='+repr(topic) in h
    algorithm = node('editorial/pending-012/preflight-012c/test_prototypes.py', classname)
    algorithm = re.sub(r'\b'+alias+r'\.', 'm.', algorithm)
    text = h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
    formal_count += sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c, ast.ClassDef) for n in c.body if isinstance(n, ast.FunctionDef))
    write(f'tests/test_{topic.replace("-","_")}_ml_articles.py', text)
assert formal_count == 75, formal_count
write('tests/test_style_flow_figure_bindings_ml_articles.py', '''"""Fourteen figure checks execute actual production MDX without fallback."""
class ProductionStyleFlowFigureChecks(__import__('test_style_flow_figures').StyleFlowFigureChecks):
    production=True
''')
methods = {
    'normalizing-flows': 'Single AI author read finite-flow construction and Real NVP change-of-variable sections. Eight paired equations and four explained exercises; original sinh density, both gradients, analytic sample MLE, independent CDF/quadrature and two-preimage counterexample. No continuous-flow or image benchmark reproduction.',
    'realnvp': 'Single AI author checked Real NVP v3 coupling/inverse/masks and fixed later nflows variant. Seven paired equations and four explained exercises; original20-parameter 2D flow, full manual gradients, numerical Jacobian, inverse and retained held-out NLL failure. No original image architecture or benchmark reproduction.',
    'stylegan': 'Single AI author checked selected StyleGAN1 architecture/mixing/truncation, StyleGAN2 weight demodulation, fixed author code and StyleGAN3 abstract only. Eight paired equations and four exercises; original61-parameter 1D generator and all gradients. Fit is supervised teacher regression, not GAN training or semantic-control evidence.'}
checks = {
    'normalizing-flows': [{'en':'Checked two parameter gradients, analytic MLE, independent CDF derivative and data-space quadrature, determinant sign/volume and folded-square density. Degenerate variance and numerical bounds stated.', 'zh':'核两参数梯度、解析MLE、独立CDF导数/数据空间求积、行列式符号/体积及平方折叠密度；明确退化方差与数值边界。'}],
    'realnvp': [{'en':'Checked all20 gradients including direct negative-logdet derivative, full finite-difference Jacobian, inverse/logdet cancellation, alternating masks, additive case and batch averaging. Held-out NLL worsens in the retained deterministic experiment.', 'zh':'核全部20参数梯度及负logdet直接导数、完整有限差分雅可比、逆变换/logdet相消、交替掩码、加性情形及批平均；保留确定实验中的留出NLL变差。'}],
    'stylegan': [{'en':'Checked all61 gradients, AdaIN epsilon/constant channel, fixed-noise style mixing, zero truncation versus random noise, demodulation iid assumption/correlated counterexample. Version and noncommercial-reference limits explicit.', 'zh':'核全部61参数梯度、AdaIN稳定项/常量通道、固定噪声风格混合、零截断与随机噪声区别、解调iid假设及相关反例；明确版本和非商业参考限制。'}]}
text = (R/'scripts/publish-vqgan-012b.py').read_text().replace('012b','012c').replace('vqgan','style-flow').replace('test_style-flow','test_style_flow')
text = re.sub(r'^TOPICS=.*$', 'TOPICS='+repr(TOPICS), text, flags=re.M)
a,b = text.index('METHODS='),text.index('\ndef sha'); text = text[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\n'+text[b:]
text = text.replace("evidence['totalTests']==108", "evidence['totalTests']==69").replace("len(browser['results'])==24", "len(browser['results'])==18").replace('assert len(rows)==8','assert len(rows)==9').replace("acceptance['formalTests']==116", "acceptance['formalTests']==75").replace('2026-09-13','2026-09-20')
a=text.index("'checks':CHECKS[topic]+");b=text.index("\n            'files':",a)
figure = {'en':'Four SVG variants bind each actual bilingual program. Group passed14 numerical/geometry checks and18 responsive cases at390/768/1536 with four fallback fonts; six final representative screenshots actually viewed. Coupling-axis and title corrections and explicit style difference plot preserve original evidence. Full article acceptance is separate.', 'zh':'每题四SVG绑定真实双语程序；14项数值/几何与390/768/1536共18响应式组合及四字体通过，实看6张最终代表图。耦合坐标/标题修正和显式风格差值图均保留原始证据；完整文章验收另记。'}
text=text[:a]+"'checks':CHECKS[topic]+["+repr(figure)+"],"+text[b:]
text=text.replace('four topics and eight deduplicated sources','three topics and nine deduplicated sources')
write('scripts/publish-style-flow-012c.py',text)
text=(R/'scripts/validate-vqgan-stage.py').read_text().replace('012b','012c').replace('vqgan','style-flow').replace('test_style-flow','test_style_flow').replace('116','75').replace('2026-09-13','2026-09-20')
write('scripts/validate-style-flow-stage.py',text)
print('Prepared 75 expected formal checks; candidate not yet executed or frozen.')
