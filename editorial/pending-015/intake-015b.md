# 015b：从价值函数转向直接学习策略

本文件仅为下一组六题的问题规划，不是已核读来源、已写正文或完成记录。主题取自docs/batches/015.json：policy-gradients、reinforce、actor-critic、advantage-estimation、trpo、ppo。

| 主题 | 独立问题与候选教学实验 |
|---|---|
| policy-gradients | 从策略分布到期望回报梯度；小离散环境穷举轨迹，对照score-function与有限差分，明确采样分布和折扣约定。 |
| reinforce | 完整回合回报如何给动作分配梯度；记录方差和失败种子，对照带/不带动作无关基线，避免把单次更新当期望保证。 |
| actor-critic | 策略与价值估计分别学什么；原始小环境真实交互，分开演员梯度、评论家自举、终止与目标依赖。 |
| advantage-estimation | TD残差、有限回合bootstrap和lambda加权怎样形成优势估计；手算序列、逆向递推、边界及偏差/方差条件。 |
| trpo | 为什么要约束分布变化；小策略分布的KL、Fisher/曲率、近似方向与回溯检查，不把局部代理或平均KL当逐状态全局保证。 |
| ppo | 概率比与剪切代理实际剪掉什么梯度；按优势正负画精确目标，检查多轮更新与旧策略冻结，不能声称剪切直接保证ratio范围。 |

研究线索：Sutton等Policy Gradient Methods、Williams的REINFORCE、Konda/Tsitsiklis的actor-critic、Schulman等GAE/TRPO/PPO，以及官方Spinning Up对应章节/固定版本实现。具体原文、版本、许可和读取页码下一阶段核实；链接发现、缓存、正文阅读和实验复现必须分开记录。

沿研究→原型和独立检查→完整双语/四解释习题→计算图→正式候选→冻结→最终验收推进。共享数学和来源可批量读取，不能让六题变成同一篇改标题。默认单代理。未完成的200篇实质论文导读和其余配套仍属完整目标。
