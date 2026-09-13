# 第11批收尾：生成模型与自回归模型

2026-09-13。docs/batches/011.json最后两项为generative-models、autoregressive-models。以下只完成检索发现，未读论文全文、未锁GitHub版本/许可、未编程或写正文，不计新增内容。

- [Deep Learning作者官网第20章](https://www.deeplearningbook.org/contents/generative_models.html)：候选分类框架。下一步区分显式密度、隐式采样、归一化、潜变量与训练目标，避免把生成能力等同聊天或视觉好看。
- [MADE正式论文页](https://proceedings.mlr.press/v37/germain15.html)及[PDF](https://proceedings.mlr.press/v37/germain15.pdf)：搜索返回摘要的掩码与乘积分解说明。需核输入/输出degree不等号、首变量、隐藏层、顺序变换、likelihood并行与采样串行；不与视觉MAE混淆。论文页RIS日期与会议日期字段需区分，不能盲取机器日期。
- [MADE作者项目](https://github.com/mgermain/MADE)：仅检索发现；后续固定截止日前SHA、逐文件核读许可和核心掩码，禁止执行未知下载脚本。源码用于机制核对，不按star数背书。
- [NADE2016 JMLR论文页](https://jmlr.org/papers/v17/16-272.html)：检索发现综述/扩展文章，不冒称2011原论文。需另定位Larochelle/Murray2011原始版本，并核权重共享、归一化与复杂度。

两题拟用可枚举二进制小分布：生成模型篇比較边缘拟合却丢依赖、NLL与样本覆盖、潜变量混合；自回归篇完整chain rule、masked网络、全联合和为1、因果泄漏反例、各参数梯度、祖先采样及顺序影响。先核理论再决定程序，不能把上述草案当实验结果。

先修从已出版probability/conditional-probability/information-entropy/maximum-likelihood/attention中核稳定ID；相关文章关系通过目录复用。四篇正文至少8组有解释习题，来源至少各2项，程序实际运行，图数值+浏览器+正式候选后再冻结。完成本组才是第11批50/50，不是整版完成。
