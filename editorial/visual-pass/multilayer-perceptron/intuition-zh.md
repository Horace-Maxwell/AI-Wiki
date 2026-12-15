<h2 id="intuition">两个简单探测器就能表示XOR</h2>

两个开关控制一个信号，只有恰好打开一个开关时信号才亮。这就是XOR：(0,0)和(1,1)输出0，(1,0)和(0,1)输出1。单个仿射分数加阈值无法分开这四个角点。小网络先分别检测哪个输入更大，再把两个正差值相加，就能解决它。

多层感知机（MLP）把带参数的层与非线性激活组合在一起。这个名字不表示每个单元都使用经典感知机更新规则；现代MLP通常采用可微或分段可微单元，通过梯度训练。[D2L第5.1.1.2—5.1.1.3节](https://d2l.ai/chapter_multilayer-perceptrons/mlp.html)解释隐藏层以及纯仿射层为何可以合并；[《深度学习》第6章开篇与第6.4节](https://www.deeplearningbook.org/contents/mlp.html)分别讨论函数组合与架构选择。

本篇直接指定网络权重，没有优化器，也不声称训练找到了这些权重。先读[矩阵乘法](/zh/wiki/matrix-multiplication/)与[人工神经元](/zh/wiki/artificial-neuron/)。
