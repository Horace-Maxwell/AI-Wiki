# 015g：离线学习与离策略评价首轮研究

2026-09-23，单AI作者，事实截点2026-09-04。原文件仅缓存/private/tmp/aiwiki-offline-evaluation-015g。未执行或复制上游程序/图。来源定位与SHA见research-inputs-015g/cache-manifest.json。

| 来源 | 实际阅读 | 可支持范围与限制 |
|---|---|---|
| Levine、Kumar、Tucker、Fu，Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems，arXiv2005.01643v3 | 43页PDF物理7/9/10/18/19全文，首页前650字符身份；其他页仅标题/关键词定位，未核全文 | 固定数据区别于普通off-policy继续采样，行为变化/训练中未知动作的Bellman误差，IS/WIS基本问题。p9充分覆盖脚注属2020作者当时陈述，不能当2026综述；行为克隆界引用原作未直接核，本文暂不采纳其强形式。p18末段OOD状态却写d_beta的分布记号与上下文不符，原创讲解自己明确d_pi/d_mu，不照抄该疑似笔误。 |
| Kumar、Zhou、Tucker、Levine，CQL，NeurIPS33，2020 | 官方13页PDF3—4全文，首页650字符身份，第4页图实际查看 | 式1与式2的点态/策略期望下界不同；经验Bellman、覆盖与足够alpha等条件。式4离散CQL(H)为logsumexp减数据Q加Bellman误差。未读全部附录证明、算法后续页/全部实验；不能把有限梯度教学版或任意神经近似称下界保证。 |
| Jiang、Li，Doubly Robust Off-policy Value Evaluation for Reinforcement Learning，ICML2016/PMLR48:652–661 | 官方10页PDF2—4全文（初次page3截断后完整重读），首页650字符身份；第4页图实际查看 | 有限时域固定目标，IS/逐步IS/WIS及序列DR递推；目标与拟合模型需独立于评价样本，模型和目标彼此不必独立。已知行为概率时无偏论证，与未知行为估计下渐近稳健区分。奖励/转移随机性不会被正确Q消除；CI只是相应假设下区间，非安全部署证书。未读完整附录/全部实验，不把DR-v2简化当严格无偏。 |
| CQL作者仓库d67dbe9cf5d2b96e3b462b6146f249b3d6569796 | 固定2020-09-14；README54行全读；atari多头quantile_agent.py141—174/219—243，d4rl cql.py194—282。atari/LICENSE只读开头17行身份，d4rl/LICENSE全21行MIT | Atari版是在QR-DQN上加期望Q的logsumexp惩罚，本文若用标量表不能称逐行复现；连续动作版另有采样密度修正/temp/拉格朗日变体，不能把离散求和直接搬过去。README标D4RL数据变化与参数异于原稿，数字不作当前榜单。各子目录许可不同，全文未审的atari许可不称完整法律审查；不复制或执行。 |
| Dudík、Langford、Li，Doubly Robust Policy Evaluation and Learning，arXiv1103.4601v2 | 仅arXiv书目/摘要，PDF9页已缓存/提取，正文未读 | 定位contextual-bandit历史来源，暂不据缓存宣称读完或用作独立实证。 |

## 版本与需要防止的误读

离线教程v1为2020-05-04，选定v3为2020-11-01。CQL采用官方会议PDF，不据作者仓库2020-09-14的更新时间替代论文发表时间。DR2016采用PMLR原文；DR2011首发2011-03-23、v2为2011-05-06，当前只作来源定位。

CQL式2只保证特定条件下策略平均价值的下界，不是每个Q点的下界。原文正则/抽样假设和现实零覆盖示例要分开：无日志支持的动作无法仅靠数据识别；有限惩罚步数也不自动满足定理。连续实现“Subtract the log likelihood of data”的注释实际减的是数据动作Q均值，核读以表达式为准。

DR不能把小样本某次输出接近真值称无偏验证；用有限路径完整枚举求期望才能核条件。WIS归一后一般有偏；全零权重需显式报告无法计算，不静默填零。数据应按独立轨迹而非相关转移当样本，评估重用数据做选模会改变固定策略结论。长时域权重积可能方差很大；ESS是权重集中程度的诊断，不是置信区间本身。

## 待做

原创算术探针、两个完整程序、全种子/覆盖场景、双语稿及源段对应、图、候选、冻结和页面验收尚未做。不能把本记录算新正文或论文导读。
