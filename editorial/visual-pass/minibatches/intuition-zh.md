<h2 id="intuition">不读完所有样本，也能估计梯度</h2>

训练目标常常是许多逐样本损失的平均。小批量不读完整个数据集，只用较小一组来算更新；这可以减少每次更新前的工作量，也便于高效数组运算，但会引入采样波动。因此批量大小同时影响统计与执行成本。

[《深度学习》第8.1.3和8.3.1节](https://www.deeplearningbook.org/contents/optimization.html)讨论基于样本估计梯度。[D2L第12.5.2节](https://d2l.ai/chapter_optimization/minibatch-sgd.html)给出小批量平均和独立抽样的标准误差论证。本篇精确比较两种采样方式，不让“随机批量”掩盖假设。

先读[经验风险](/zh/wiki/empirical-risk/)与[期望和方差](/zh/wiki/expectation-variance/)。下面所有计算针对指定参数处的有限训练目标，没有估计测试表现。
