<h2 id="intuition">误差信号可能变得小到不起作用</h2>

模型的预测误差还很大，早期层收到的导数却可能很小，因为中间一连串运算在信号传到前就把它缩小了。这不同于模型已接近有用最优点而梯度变小，也不同于计算图断开造成的零梯度。

前馈网络的层数和循环网络展开后的时间步，都会带来导数连乘。[Pascanu、Mikolov和Bengio的2013年论文第1—2.1节](https://proceedings.mlr.press/v28/pascanu13.pdf#page=2)用雅可比分析时间上的贡献，[D2L第5.4.1节](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html)介绍前馈情形。本篇用精确的二维例子，把范数界和实际方向区分开。

先读[链式法则](/zh/wiki/chain-rule/)、[雅可比矩阵](/zh/wiki/jacobian/)以及[sigmoid与tanh](/zh/wiki/sigmoid-tanh/)。程序在固定参数下测量输入导数与传递梯度，没有训练循环模型。
