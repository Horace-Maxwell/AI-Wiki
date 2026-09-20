"""Create isolated-candidate tooling and production-MDX checks for the five013e topics."""
from pathlib import Path
import ast,json,re
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def write(name,s):
 with (R/name).open('x') as f:f.write(s)
def node(name,symbol):
 s=(R/name).read_text();n=next(n for n in ast.parse(s).body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==symbol);return ast.get_source_segment(s,n)
def main():
 settings=json.loads((P/'settings-013e.json').read_text());topics=tuple(settings)
 head=(R/'tests/test_generative_models_ml_articles.py').read_text().split('class GenerativeTests')[0]
 pub=node('tests/test_generative_models_ml_articles.py','PublicationChecks').replace("'**Answer:**' if locale=='en'","'<strong>Answer:</strong>' if locale=='en'")
 helper=node('editorial/pending-013/preflight-013e/test_prototypes.py','finite_gradient');aliases={'rlhf':'rh','reward-modeling':'rw','dpo':'dp','constitutional-ai':'co','rlai-feedback':'ai'};count=10
 for t,d in settings.items():
  lines=len((P/f"preflight-013e/{d['module']}.py").read_text().splitlines())
  h=re.sub(r"TOPIC='generative-models';FORMULAS=9;CODE_LINES=\d+;name='generative'",f"TOPIC={t!r};FORMULAS=7;CODE_LINES={lines};name={d['module']!r}",head).replace('pending-011','pending-013')
  algorithm=node('editorial/pending-013/preflight-013e/test_prototypes.py',d['testClass']);algorithm=re.sub(r'\b'+aliases[t]+r'\.', 'm.',algorithm)
  s=h+helper+'\n\n'+algorithm+'\n\n'+pub+"\n\nif __name__=='__main__':unittest.main()\n"
  count+=sum(n.name.startswith('test_') for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef))
  write(f'tests/test_{t.replace("-","_")}_ml_articles.py',s)
 assert count==75,count
 write('tests/test_alignment_figure_bindings_ml_articles.py','''"""Ten independent alignment/geometry checks execute production MDX."""
class ProductionAlignmentFigureChecks(__import__('test_alignment_figures').AlignmentFigureChecks):
    production=True
''')
 details={
 'rlhf':('Finite exact-expectation policy gradients, all-logit finite differences, KL gap identity and known optimum; beta0.5 finite-step residual retained. Synthetic labels, no PPO or human-feedback collection.','核全期望梯度、有限差分、KL差距恒等式与精确解；beta0.5残差保留，合成标签非PPO或真人试验。'),
 'reward-modeling':('Pairwise likelihood gradients, offset invariance, known odds, cyclic preferences, unobserved score freedom and proxy/utility reversal; no objective human-utility claim.','核成对梯度、平移不变、赔率、循环偏好、未见分数自由度和代理/效用逆转，不冒充客观人类效用。'),
 'dpo':('Reference-ratio derivation, normalizer cancellation, all-logit finite differences, exact policy and unobserved logit/probability distinction; finite-data assumptions explicit.','核参考概率比、归一化抵消、全梯度与精确策略，未见logit不动不等于概率不变；有限数据条件明确。'),
 'constitutional-ai':('Original paper retains human helpfulness labels. Rule-based arithmetic analogy separates revisions, smoothed SFT, mixed soft labels and an exact policy oracle; no actual CAI model or safety benchmark.','原工作保留人类有用性标签；规则算术类比分开修订、平滑SFT、混合软标签和精确策略参照，没有实际CAI模型或安全基准。'),
 'rlai-feedback':('Order probabilities aligned by candidate identity; style bias survives; direct rating endpoints and distilled likelihood verified. Strict-tie convention and unequal reward scales explicit; no AI calls.','核按候选身份对齐顺序、风格偏差保留、直接评分端点及蒸馏似然；平局约定与奖励尺度差明示，未调用AI。')}
 methods={t:'Single AI author. '+ ' '.join(x['note']['en'] for x in d['sources'])+' Seven paired equations and four explained exercises. '+details[t][0] for t,d in settings.items()}
 checks={t:[dict(en=details[t][0],zh=details[t][1])] for t in topics}
 s=(R/'scripts/publish-finetuning-013d.py').read_text();a=s.index('METHODS=');b=s.index('\ndef sha',a)
 s=s[:a]+'METHODS='+repr(methods)+'\nCHECKS='+repr(checks)+'\nSOURCE_LOCATORS={}\n'+s[b:]
 s,n=re.subn(r'^TOPICS=.*$', 'TOPICS='+repr(topics),s,count=1,flags=re.M);assert n==1
 for a,b in [('013d','013e'),('==77','==65'),('==89','==75'),('==36','==30'),('all six teaching','all five teaching'),('test_finetuning_figures','test_alignment_figures'),('test_finetuning_figure_bindings','test_alignment_figure_bindings'),("len(rows)==7 and len(seen)==8 and reused=={'ouyang-instructgpt-2022-v1'}","len(rows)==6 and len(seen)==6 and not reused"),('Registered six topics and seven new sources; one exact existing object reused','Registered five topics and six new sources'),('11 numeric/geometry tests and36 responsive cases','10 numeric/geometry tests and30 responsive cases'),('Twelve selected captures checked:seven final directly viewed,five byte-identical to previously viewed images.','Ten selected final captures directly viewed.'),('11数值/几何与36响应式组合','10数值/几何与30响应式组合'),('核查12张图：7张最终图实看、5张与已看图SHA相同','实看10张最终图')]:s=s.replace(a,b)
 s=s.replace("'render-finetuning-examples.py'","'render-alignment-examples.py','render-finetuning-examples.py'")
 write('scripts/publish-alignment-013e.py',s)
 s=(R/'scripts/validate-finetuning-stage.py').read_text()
 for a,b in [('013d','013e'),('publish-finetuning','publish-alignment'),('test_finetuning_figures','test_alignment_figures'),('test_finetuning_figure_bindings','test_alignment_figure_bindings'),('==89','==75'),("'formalTests':89","'formalTests':75"),(';89 tests',';75 tests'),('corrected-','initial-')]:s=s.replace(a,b)
 s=s.replace("'render-finetuning-examples.py'","'render-alignment-examples.py','render-finetuning-examples.py'")
 write('scripts/validate-alignment-stage.py',s)
 print('Five formal suites and ten figure checks prepared;75 expected.')
if __name__=='__main__':main()
