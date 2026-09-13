"""Create 011o publication tools once; preserve earlier applied publishers."""
from pathlib import Path
import ast,re
R=Path(__file__).resolve().parents[1]
def write(path,s):
 with (R/path).open('x') as f:f.write(s)
def adapt(path):
 s=(R/path).read_text()
 for a,b in [('011n','011o'),('music-information-retrieval','generative-models'),('music-generation','autoregressive-models'),('music','generative'),('examples/audio','examples/generative')]:s=s.replace(a,b)
 return s
def cls(path,name):
 s=(R/path).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,ast.ClassDef) and n.name==name);return ast.get_source_segment(s,n)
s=adapt('scripts/insert-music-figures.py');a=s.index('CAPTIONS=');b=s.index('\n\ndef sha',a)
s=s[:a]+'''CAPTIONS={'generative-models': ('Exact distributions, sample validity, finite and infinite losses, and a high-dimensional mixture separate the questions a generative model must answer.', '精确分布、样本有效率、有限与无限损失及高维混合，区分生成模型需要回答的不同问题。'), 'autoregressive-models': ('Actual masks, normalized joints, training curves and a copying counterexample connect probability rules with neural computation.', '实际掩码、归一化联合、训练曲线与复制反例，把概率规则和神经计算连接起来。')}'''+s[b:]
write('scripts/insert-generative-figures.py',s)
write('scripts/record-generative-integrated-checkpoint.py',adapt('scripts/record-music-integrated-checkpoint.py'))
head=(R/'tests/test_music_information_retrieval_ml_articles.py').read_text().split('class MIRTests')[0]
publication=cls('tests/test_music_information_retrieval_ml_articles.py','PublicationChecks').replace('music-figure','generative-figure').replace('examples/audio','examples/generative')
examples=cls('scripts/check-generative-drafts.py','ArticleExamples')
for topic,name,classname,formulas in [('generative-models','generative','GenerativeTests',9),('autoregressive-models','autoregressive','AutoregressiveTests',10)]:
 count=len((R/f'editorial/pending-011/preflight-011o/{name}.py').read_text().splitlines())
 h=re.sub(r"TOPIC='music-information-retrieval';FORMULAS=8;CODE_LINES=\d+;name='mir'",f'TOPIC={topic!r};FORMULAS={formulas};CODE_LINES={count};name={name!r}',head)
 assert "TOPIC="+repr(topic) in h
 algorithm=cls('editorial/pending-011/preflight-011o/test_prototypes.py',classname);algorithm=re.sub(r'\b'+name+r'\.', 'm.',algorithm)
 assert 'stdout.json' not in algorithm
 write(f'tests/test_{topic.replace("-","_")}_ml_articles.py',h+'from fractions import Fraction\n\n'+algorithm+'\n\n'+examples+'\n\n'+publication+"\n\nif __name__=='__main__':unittest.main()\n")
write('tests/test_generative_figure_bindings_ml_articles.py','''"""Eleven generative figure checks execute production MDX without fallback."""
class ProductionGenerativeFigureChecks(__import__('test_generative_figures').GenerativeFigureChecks):
    production=True
''')
s=adapt('scripts/publish-music-011n.py');a=s.index('METHODS=');b=s.index('\ndef sha',a)
s=s[:a]+'''METHODS={'generative-models':'Single AI author checked scoped textbook, GAN and Theis mixture arguments plus VAE/flow/score author notes. Nine paired equations and four explained exercises; original exact binary distributions, constrained EM, support failure and likelihood/validity counterexamples. Six-family overview does not claim six implementations or real-data performance.', 'autoregressive-models':'Single AI author checked scoped NADE2011, MADE2015 and fixed author masks. Ten paired equations, four explained exercises; normalization proof, strict degree masks, stable objective and all74 stored derivatives (40 effective parameters). Exact four-bit target, order changes and leakage tests; no media-model benchmark or independent human review.'}
CHECKS={'generative-models':[{'en':'Verified rational independent-product probabilities, NLL/KL/TV, support-failure None semantics, constrained EM feasibility and first update, and analytic128-bit mixture bound. Four bilingual explained exercises match actual results.','zh':'核验有理独立乘积、NLL/KL/TV、支持失败None语义、约束EM可行初值/首步与128比特解析混合界；四组双语解释习题对应实际结果。'}], 'autoregressive-models':[{'en':'Verified all74 stored gradients including34 masked zeros,24 order normalizations, all-coordinate causal flips, sequential product oracle,500-step exact-target training, copying mass above14 and finite logit loss despite sigmoid rounding.','zh':'核验74存储梯度含34被掩零项、24顺序归一化、全部坐标因果翻转、序贯乘积对照、500步精确目标训练、复制总和超过14及sigmoid舍入时logit损失有限。'}]}
'''+s[b:]
s=s.replace('assert len(rows)==12','assert len(rows)==10').replace('two topics and twelve','two topics and ten')
s=s.replace('Condition-prefix labeling corrected against actual shifted-input code with original figures preserved.','English mobile title overflow corrected with original figures and failed browser evidence preserved.').replace('条件前缀标注按真实移位输入修正并保留原图。','英文手机标题越界修正，保留原图和失败浏览器证据。')
write('scripts/publish-generative-011o.py',s)
write('scripts/validate-generative-stage.py',adapt('scripts/validate-music-stage.py'))
print('Created insertion, integration, formal tests, publisher and candidate validator.')
