# 015c：连续动作与最大熵目标

下一组四题取自docs/batches/015.json：ddpg、td3、sac、maximum-entropy-rl。本文件是问题规划；没有新论文核读、程序或正文完成主张。

| 主题 | 独立教学问题 | 原创计算候选 |
|---|---|---|
| ddpg | 连续动作不能枚举argmax时，怎样通过评论家的动作导数更新确定性演员？ | 有界一维动作的小控制系统，解析动作梯度与有限差分对照，明确在线/目标网络、回放分布、停止梯度和探索噪声。 |
| td3 | 双评论家取较小值、目标动作平滑和延迟演员更新各自改了哪里？ | 与同一DDPG环境对照；分别验证噪声裁剪、动作界限、目标最小值、更新时钟和相关估计器的局限，保留全部种子。 |
| maximum-entropy-rl | 给策略奖励熵后，优化目标、Bellman备份和最优动作分布怎样改变？ | 有限动作精确枚举soft Bellman和log-sum-exp；温度变化、奖励平移、熵上界及零温极限。以基础目标解释SAC，不与实现篇重复。 |
| sac | 随机演员怎样同时优化回报和熵，重参数化与tanh变换有什么作用？ | 小高斯演员和双评论家；检查log密度变换的Jacobian、温度损失的约定、终止掩码和边界数值，明确教学模型及真实训练范围。 |

候选原文线索：Deterministic Policy Gradient、Continuous Control with Deep Reinforcement Learning、Addressing Function Approximation Error in Actor-Critic Methods、Soft Actor-Critic及其后续版本；最大熵控制/推断文献用于目标推导。GitHub优先官方或作者固定提交，与原文逐项对照，不将缓存、README概览和实现执行混为一谈。

先确定统一奖励/熵/温度符号及目标网络时序，再按最大熵目标先于SAC的先修关系写作。核读、六节完整双语、每题四解释习题、真实程序和边界检查、计算图、正式候选及全站验收仍须逐项完成。下一组model-based-rl和dyna留待其后，200实质论文导读与配套深化仍属全目标。
