<h2 id="intuition">两个任务可以互相借证据</h2>

假设两个传感器测量相似的量，各自只有少量带噪读数。完全分开拟合会忽略潜在相似性，硬要求均值完全一样又可能抹掉真实差别。多任务学习介于两者之间：通过共享参数、表示或约束，同时保留各任务自己的输出。

[Caruana《Multitask Learning》第1.1–1.3节](https://www.cs.cornell.edu/~caruana/mlj97.pdf#page=1)研究相关任务一起学习，包括共享神经表示。它是一类方法，不是单个优化器。[Pan 与 Yang 综述第2.1节](https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf#page=2)对比同时学习任务与侧重源到目标的迁移。术语有交集，实验应写清优化哪些任务、关心哪些结果。

本例用耦合惩罚拟合两个标量回归均值，不用神经网络也能把共享的收益和伤害算清楚。先读[偏差与方差](/zh/wiki/bias-variance/)及[正则化](/zh/wiki/regularization/)。
