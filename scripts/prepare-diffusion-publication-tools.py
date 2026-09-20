"""One-shot 012d production-path tests and guarded candidate tools; no publication."""
from pathlib import Path
import ast,re
R=Path(__file__).resolve().parents[1]
TOPICS=('ddpm','ddim','score-matching','score-sde')
def write(path,text):
 with (R/path).open('x') as f:f.write(text)
def node(path,name):
 text=(R/path).read_text();item=next(n for n in ast.parse(text).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name);return ast.get_source_segment(text,item)
head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
publication=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
examples=node('scripts/check-diffusion-drafts.py','ArticleCalculations');helper=node('editorial/pending-012/preflight-012d/test_prototypes.py','fd')
count=15
for topic,name,cls,alias,formulas in [('ddpm','ddpm','DDPM','d',10),('ddim','ddim','DDIM','i',8),('score-matching','score_matching','ScoreMatching','m',11),('score-sde','score_sde','ScoreSDE','s',10)]:
 lines=len((R/f'editorial/pending-012/preflight-012d/{name}.py').read_text().splitlines())
 h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f'TOPIC={topic!r};FORMULAS={formulas};CODE_LINES={lines};name={name!r}',head).replace('pending-011','pending-012')
 algorithm=node('editorial/pending-012/preflight-012d/test_prototypes.py',cls);algorithm=re.sub(r'\b'+alias+r'\.', 'm.',algorithm)
 text=h+'from numpy.testing import assert_allclose as close\n\n'+helper+'\n\n'+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n"
 count+=sum(n.name.startswith('test_') for c in ast.parse(text).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',text)
assert count==91,count
write('tests/test_diffusion_figure_bindings_ml_articles.py','''"""Fifteen figure checks execute production MDX, never preflight programs."""
class ProductionDiffusionFigureChecks(__import__('test_diffusion_figures').DiffusionFigureChecks):
    production=True
''')
methods={
'ddpm':'Single AI author checked DDPM v2 selected equations5-14, algorithms1-2 and fixed author posterior/sampling code. Ten paired equations/four explained exercises; original48-parameter population Gaussian regression with all gradients, posterior precision, KL weighting and reverse-variance/prior counterexamples. No image benchmark or endpoint decoder reproduction.',
'ddim':'Single AI author checked DDIM v4 selected theorem1 conditions, update/subsequence and fixed author sampler. Eight paired equations/four explained exercises; original analytic Gaussian denoiser, skipped transitions, eta, one-jump conditional-mean variance and finite-step/prior effects. Positive-variance theorem and eta-zero limit separated; no neural training or image reproduction.',
'score-matching':'Single AI author checked Hyvarinen2005 theorem1/boundary assumptions and Vincent2011 section4.2. Eleven paired equations/four explained exercises; original quartic energy, all3 parameter gradients of implicit/DSM objectives, independent Fisher integration, smoothed target and uniform-boundary counterexample. No asymptotic theorem or image reproduction.',
'score-sde':'Single AI author checked Score SDE v2 official HTML selected sections3/4.3/D.2 and fixed author JAX reverse/loss/Euler files. Ten paired equations/four explained exercises; exact Gaussian score isolates reverse-clock signs, half-score probability flow, independent Jacobian/log density and EM/RK4 errors. State-independent scalar diffusion only; no neural-score training.'}
checks={t:[{'en':methods[t],'zh':{
'ddpm':'核48参数梯度、高斯后验独立完成平方、KL/MSE权重、条件期望、三方差策略、终端先验与采样矩；区分末步展示与连续高斯参考。',
'ddim':'核累计alpha、跳步/eta及端点、确定性条件、一步条件均值方差、有限步与标准先验差异；明确正方差定理与零方差极限，不复用不同日程的DDPM参数。',
'score-matching':'核三参数隐式/DSM梯度、配分函数与空间导数、独立Fisher积分、3.125常数、平滑目标与uniform边界反例；a正值保证本四次能量可积分。',
'score-sde':'核反向时钟符号、半score漂移、独立连续矩/雅可比/似然符号、EM离散矩及RK4收敛、错误删噪漂移；精确高斯score不冒充神经训练。'}[t]}] for t in TOPICS}
s=(R/'scripts/publish-style-flow-012c.py').read_text().replace('012c','012d').replace('style-flow','diffusion').replace('style_flow','diffusion')
s=re.sub(r'^TOPICS=.*$','TOPICS='+repr(TOPICS),s,flags=re.M);a=s.index('METHODS=');b=s.index('\ndef sha',a);s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\n'+s[b:]
s=s.replace("evidence['totalTests']==69","evidence['totalTests']==83").replace("len(browser['results'])==18","len(browser['results'])==24").replace('assert len(rows)==9','assert len(rows)==10').replace("acceptance['formalTests']==75","acceptance['formalTests']==91").replace('three topics and nine deduplicated sources','four topics and ten deduplicated sources')
a=s.index("'checks':CHECKS[topic]+");b=s.index("\n            'files':",a)
figure={'en':'Four computed SVG variants per topic. Fifteen numeric/geometry tests and24 responsive cases passed; eight final Chinese-mobile/English-desktop screenshots actually inspected. Axis and evidence corrections retained. Full article-page acceptance recorded separately.','zh':'每题四张计算SVG；15数值/几何与24响应式组合通过，实看8张最终中文手机/英文桌面图。轴标及证据修订保留；完整文章页面验收另记。'}
s=s[:a]+"'checks':CHECKS[topic]+["+repr(figure)+"],"+s[b:];write('scripts/publish-diffusion-012d.py',s)
s=(R/'scripts/validate-style-flow-stage.py').read_text().replace('012c','012d').replace('style-flow','diffusion').replace('style_flow','diffusion').replace('75','91');write('scripts/validate-diffusion-stage.py',s)
print('Prepared 91 expected formal checks; not executed or frozen.')
