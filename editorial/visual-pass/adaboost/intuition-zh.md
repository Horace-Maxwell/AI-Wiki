<h2 id="intuition">下一个学习器面对不同的训练重点</h2>

看一条直线上的三条训练记录：`(0, -1)`、`(1, +1)`、`(2, -1)`。单个阈值无法把中间的正类点单独隔开，最多分对两条，总会错一条。AdaBoost 依次构造这样的简单分类器，在拟合下一个模型前，先调整哪些训练错误更重要。

在本例中，第一个学习器处处预测 −1，只分错中间那条记录。AdaBoost 把这条记录在训练权重中的份额从 1/3 提高到 1/2，使下一个学习器更有动力分对它，哪怕代价是在别处出错。之前的学习器仍留在最终组合里，各自保留自己的投票系数。

这里需要分清两种权重：样本权重属于训练记录，决定下一次拟合更看重谁；组合系数属于已经拟合的分类器，决定它对最终预测的贡献。[在线学习中的 Hedge](/zh/wiki/online-learning/)维护的分布给专家或行动分配权重，观察到的损失改变对它们的信任程度；AdaBoost 的分布定义在样本上，使近期分错的样本在训练中更有影响力。乘法更新使二者在数学上相连，却不能把它们的索引和用途混为一谈。[Freund 与 Schapire《A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting》](https://www.schapire.net/papers/FreundSc95.pdf)

本章只讨论 −1、+1 二元标签、确定性决策树桩，以及不缩减步长的 AdaBoost 更新。先修内容是[决策树](/zh/wiki/decision-trees/)与[经验风险](/zh/wiki/empirical-risk/)。这里的算法既不是多分类投票通式，也不是回归算法。
