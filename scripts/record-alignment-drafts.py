"""Preserve successful checks reused after the scoped bilingual 013e review."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 r=json.loads((P/'draft-validation-013e-initial.json').read_text());assert r['status']=='passed' and r['tests']==55
 for name,h in r['files'].items():assert sha(R/name)==h
 text='''# 013e：五题十篇完整双语稿

2026-09-20。单AI作者逐节核对，不是独立或人工评审。五题35显示公式对、20带解释答案的习题对、6不同原论文来源、5完整原创NumPy程序。实际MDX中提取程序运行，55检查通过；10生产schema、文案、MDX/KaTeX、字面表达式检查和5别名元数据检查通过。输入不变，reviewed副本明确复用首次成功结果，不虚报第二次运行。

| 主题 | 专业与教学检查 | 双语和数值边界 |
|---|---|---|
| RLHF | 比较→奖励→策略分开；轨迹历史含A2C/TRPO，语言例用PPO，教学实际是全枚举梯度 | 7公式/4答案；.8/.8/16/17与log4；beta1参照(96,12,1)/109；beta.5有限步误差.0005586如实写出；无真人/LLM/PPO复现 |
| 奖励模型 | 负似然符号、分数偏移/尺度、比较图不连通、循环偏好、代理误差 | 7公式/4答案；未见分数-4/+4已有损失相同，政策概率.003477/.912278；代理升高而独立合成效用降至-.9869，不冒充真实部署失败率 |
| DPO | 配分常数抵消、参考支持与BT假设、soft标签约定、隐式奖励、共享参数界限 | 7公式/4答案；实际优化达到已知分布；未见回答logit不动、概率.2→.05936449；有限数据不等于理想等价保证 |
| 宪法式AI | 原文监督修订与AI无害性+人类有用性反馈；原则选择是人为设计 | 7公式/4答案；4回答规则类比，12修订加4伪计数得到13/16；后段用精确策略参照而非RL训练；混合概率不是平均分数再sigmoid；未宣称语言模型理解或安全性能 |
| AI反馈 | 身份对齐后平均顺序；位置偏差与风格偏差；蒸馏和直接评分；一致率与策略质量不同 | 7公式/4答案；三比较平衡后.606246/.393754/.5；仅1/3严格同序，平局规则与Lee的argmax指标明确不同；两奖励尺度不同，同beta不当公平比较 |

文案从具体反例切入，去除泛泛价值宣言，保留假设、局限和实际贡献归属。中文宪法式AI首句初稿出现无意义自我修正，已在组稿前保留并改正，见draft-revisions-013e/constitutional-opening。源码、公式、数值、引用、章节锚点和习题论点对应。原摘要论文v1的正log-sigmoid排印没有被照搬成最小化损失；详见研究记录。

下一步20计算SVG、数值/几何和浏览器图检查，图文集成，再正式候选/冻结/发布/整页验收。十篇尚未计入生产；当前仍619主题/1238正文。不要重跑configure或assemble覆盖这些稿件。程序统一demo()返回JSON，测试类映射在settings-013e.json。
'''
 out=P/'source-evidence-013e-drafts.md';assert not out.exists();out.write_text(text)
 reused=[]
 for name,ext in [('draft-validation','json'),('draft-tests','txt'),('schema','json'),('schema','txt'),('prose','json'),('prose','txt'),('mdx','txt'),('literal','txt')]:
  a=P/f'{name}-013e-initial.{ext}';b=P/f'{name}-013e-reviewed.{ext}';assert not b.exists();shutil.copyfile(a,b);reused.append(dict(source=str(a.relative_to(R)),destination=str(b.relative_to(R)),sha256=sha(a)))
 with (P/'draft-review-reuse-013e.json').open('x') as f:json.dump(dict(method='Successful initial reports explicitly reused after unchanged bilingual review; no fresh execution claim.',files=reused),f,indent=2);f.write('\n')
 print('Five complete bilingual drafts reviewed; successful unchanged checks preserved, no publication.')
if __name__=='__main__':main()
