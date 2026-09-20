"""Bind the unchanged successful013f draft checks after bilingual review."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 r=json.loads((P/'draft-validation-013f-initial.json').read_text());assert r['status']=='passed' and r['tests']==66
 for name,h in r['files'].items():assert sha(R/name)==h
 text='''# 013f：推理六题十二篇完整双语稿

2026-09-20。单AI作者逐节自查，非人工或独立同行审校。六题42显示公式对、24解释答案对、6原论文来源、6完整原创程序。66检查直接执行实际MDX程序；十二稿schema、文案、MDX/KaTeX、字面表达式和六别名元数据检查通过。reviewed副本明确复用未变输入的初次成功报告，不虚报重新运行。

| 主题 | 专业、教学与双语核对 |
|---|---|
| chain-of-thought | 条件链式分解、联合MAP/贪心/边缘决策区别；生成文字不是完整内部计算记录。表格联合质量.33/.22/.045/.405，最终正确.375与全步骤有效.33分开；四答案与7公式逐语言一致 |
| self-consistency | 众数不等于多数；解析18/18.0/36/2、首次出现平票。精确多项计数按iid排列对平票均分是期望，不偷换实际规则。相关冲击rho.4极限.76；错误众数51票正确率.01567782；7公式/4答案一致 |
| tree-of-thoughts | 单元、生成、估值与控制分开；精确有理数规则代替LM。1/5/20宽失败，100/1000成功；1078生成数与517独特访问数不能速度直比。6/(1-3/4)及36操作上界、card守恒、去重条件均核；7公式/4答案一致 |
| test-time-compute | 明示完美验证器与已知概率，at-least-one成功不是投票准确率。DP与穷举一致，(2,3,6,1)为2.683856，误估2.381404、扣4探测单位后2.338。修订可破坏正确答案；Snell难度估计成本未计的范围明确；7公式/4答案一致 |
| process-supervision | 首错本身有监督，之后截断；原PRM中性标签与本例二元区分；Lightman固定生成器非RL，Snell未来价值非局部语义正确。72解/144步保留108，oracle残差特征不冒称学会数学。PRM乘积非自动校准概率；7公式/4答案一致 |
| verifiable-rewards | 有界AST不执行代码；整数/四运算/精确多重集与值联合。24及6*4弱接受而严格拒绝。真实有限策略梯度不是PPO/GRPO，标准化优势只作独立示意；.33129851与.97374794及有限步误差如实对应。R1-Zero与完整R1奖励来源区分；7公式/4答案一致 |

所有开场是明确原创例子，来源靠近论点，假设、成本单位、计算范围及限制双语对应。初始过程程序未拒绝NaN正则已保留失败并修复；正文组稿后未改，正常stdout未变。十二稿待24计算SVG、正式候选、冻结和完整页面出版验收；生产仍624/1248。
'''
 out=P/'source-evidence-013f-drafts.md';assert not out.exists();out.write_text(text)
 reused=[]
 for n,e in [('draft-validation','json'),('draft-tests','txt'),('schema','json'),('schema','txt'),('prose','json'),('prose','txt'),('mdx','txt'),('literal','txt')]:
  a=P/f'{n}-013f-initial.{e}';b=P/f'{n}-013f-reviewed.{e}';assert not b.exists();shutil.copyfile(a,b);reused.append(dict(source=str(a.relative_to(R)),destination=str(b.relative_to(R)),sha256=sha(a)))
 with (P/'draft-review-reuse-013f.json').open('x') as f:json.dump(dict(method='Successful initial checks reused after unchanged bilingual review; no new execution claimed.',files=reused),f,indent=2);f.write('\n')
 print('Six complete bilingual manuscripts reviewed; no publication.')
if __name__=='__main__':main()
