<h2 id="intuition">一个能调节反应的计算单元</h2>

想象一台接收两个测量值的分拣机器：它先把每个输入乘以各自权重，加上一个偏置，再把结果送进响应函数。这就是常见人工神经元的基本算式。正权重会让输入增大时分数升高，负权重则让分数降低；就算所有输入都是零，偏置也能决定起始水平。

“神经元”在这里是宽松的类比。这套标量运算没有模拟离子通道、脉冲、树突动态或脑细胞的生理过程。[《深度学习》第6章开篇](https://www.deeplearningbook.org/contents/mlp.html)明确把生物启发视为宽松联系。[D2L第5.1.1节](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html)用仿射映射与逐元素非线性描述网络层。本篇只拆开一个单元，让每个数字都能追踪。

先读[点积](/zh/wiki/inner-products/)与[链式法则](/zh/wiki/chain-rule/)。[感知机算法](/zh/wiki/perceptron/)是一种使用阈值的具体学习规则；“人工神经元”指更广的一类计算部件。
