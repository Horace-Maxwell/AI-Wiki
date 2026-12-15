<h2 id="intuition">两个传播方向，要求不同尺度</h2>

一个两输入、六输出的全连接层，前向时每个输出相加两项，反向时每个输入梯度可能相加六项。能保持典型前向方差的权重尺度，不一定能保持典型反向方差。Xavier 初始化在这两个连接数之间取折中。

它也叫 Glorot 初始化。[Glorot与Bengio的2010年论文第4.2.1节](https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf#page=5)在线性化情形推导归一化初始化，[D2L第5.4.2.2节](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html)解释方差计算。本篇用可精确枚举的两输入、六输出例子把这一折中讲清楚。

先读[参数初始化](/zh/wiki/initialization/)与[期望和方差](/zh/wiki/expectation-variance/)。公式讨论初始化分布及指定独立性假设，不保证每个有限抽样矩阵都恰好满足总体结论。
