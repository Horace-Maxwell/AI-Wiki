"""One-time clarification of mixture denominators and finite-precision sigmoid."""
from pathlib import Path
import re,shutil
R=Path(__file__).resolve().parents[1];D=R/'editorial/pending-011/drafts-011o';B=R/'editorial/pending-011/draft-revisions-011o/definitions-precision'
B.mkdir(parents=True,exist_ok=False)
changes={
('generative-models','en'):[('A model notices that each position is one half of the time','A model notices that each position contains 1 in half of the observations'),('We fit the mixture using the exact weights $P(x)$ rather than a sampled dataset.','Let $Q_z(x)$ denote the Bernoulli product within component $z$. We fit the mixture using the exact weights $P(x)$ rather than a sampled dataset.'),('The M-step updates the weights and the expected bit frequencies.','The following update requires $c_z>0$ for every component. Our positive initial weights and $0<\\epsilon<1/2$ keep the component probabilities and expected weights positive. The M-step updates the weights and the expected bit frequencies.')],
('generative-models','zh'):[('我们用真实分布的精确权重$P(x)$拟合混合模型','用$Q_z(x)$表示成分$z$内的Bernoulli乘积。我们用真实分布的精确权重$P(x)$拟合混合模型'),('M步更新混合权重与期望比特频率。','下面的更新要求每个成分$c_z>0$。本例初始权重为正，且$0<\\epsilon<1/2$，使成分概率与期望权重保持为正。M步更新混合权重与期望比特频率。')],
('autoregressive-models','en'):[('Our sigmoid outputs define probabilities strictly between zero and one under the bounded parameters used here.','Mathematically, a sigmoid at a finite logit is strictly between zero and one. Floating-point evaluation can nevertheless round a result to one; the objective below computes log probabilities from logits to avoid taking the logarithm of that rounded endpoint.')],
('autoregressive-models','zh'):[('本例的有界参数使sigmoid输出严格处于0与1之间。','数学上，有限logit的sigmoid严格处于0与1之间，但浮点计算仍可能把结果舍入为1。后面的目标直接从logit计算对数概率，避免对舍入后的端点取对数。')]
}
for (topic,lang),edits in changes.items():
 p=D/topic/(lang+'.mdx');old=p.read_text();new=old
 with (B/(topic+'.'+lang+'.mdx')).open('x') as f:f.write(old)
 for a,b in edits:assert new.count(a)==1,(topic,lang,a);new=new.replace(a,b)
 for pattern in [r'^---\n.*?\n---\n',r'```.*?```',r'^\$\$\n.*?\n\$\$$',r'https://[^\s)]+']:
  assert re.findall(pattern,old,re.S|re.M)==re.findall(pattern,new,re.S|re.M)
 p.write_text(new)
checker=R/'scripts/check-generative-drafts.py';shutil.copy2(checker,B/checker.name);s=checker.read_text();needle="            self.assertEqual(d['parameter_count'],74);"
addition="            extreme={k:np.full_like(v,20) for k,v in m.initialize().items()};r=m.objective(m.all_states(),extreme);self.assertTrue(np.any(r['probabilities']==1));self.assertTrue(np.isfinite(r['log_joint']).all())\n"
assert s.count(needle)==1;checker.write_text(s.replace(needle,addition+needle))
(B/'REASON.md').write_text('''# 011o定义与浮点边界修正

2026-09-13。初44检查/schema/语法通过，逐段AI自查补成分Q_z定义、EM分母c_z>0及正初始化/epsilon条件，修英文开场的含混频率措辞。自回归原说有界参数保证程序sigmoid严格不取端点，忽略浮点舍入；现区分数学性质和实际可舍入为1，补极端有界数组的概率=1而稳定log_joint有限检查。原四篇及checker保留；显示公式、完整程序、front和URL未变，原型checkpoint不变。最终采用重新运行的reviewed报告，初始成功记录不证明修正版。
''')
print('Clarified four drafts; protected math/code/references preserved.')
