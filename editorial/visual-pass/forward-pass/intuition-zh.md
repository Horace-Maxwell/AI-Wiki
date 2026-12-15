<h2 id="intuition">先运行模型，再谈学习</h2>

前向传播用当前参数运行一次模型。它从输入出发，只有当前置依赖都算完后，才执行下一步运算。训练时，先做前向传播得到预测结果（通常还有损失），再做反向传播求导，最后由优化器更新参数。这三件事是分开的操作。

错误的前向结果，不可能靠对这个错误结果求出的正确导数来补救。因此，形状检查、中间结果核对和一个小标量参考样例，都应该放在调试开始阶段。本章把一个小批量依次送过两层仿射变换和中间的 ReLU，并让每个中间数组保持可见。

[D2L第5.3.1—5.3.2节](https://d2l.ai/chapter_multilayer-perceptrons/backprop.html)解释依赖顺序与中间变量，[《深度学习》第6章开篇](https://www.deeplearningbook.org/contents/mlp.html)介绍前馈函数复合。建议先读[矩阵乘法](/zh/wiki/matrix-multiplication/)和[多层感知机](/zh/wiki/multilayer-perceptron/)。
