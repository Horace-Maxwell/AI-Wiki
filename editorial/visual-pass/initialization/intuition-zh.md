<h2 id="intuition">一个起点，可能把网络宽度藏起来</h2>

两个隐藏单元本来各自可以学一种特征。如果它们的输入权重、偏置和输出连接全都相同，两者的输出和收到的梯度更新也会相同。在一视同仁的更新规则下，它们可能永远互为复制品：网络结构有两个单元，实际计算却像重复使用同一个特征。

参数初始化负责设定第一次更新前的状态，既要避开这类对称陷阱，也要选好数值尺度。随机种子控制一次抽取，不决定分布、尺度或参数绑定方式是否合适。

[D2L第5.4.1.3—5.4.2节](https://d2l.ai/chapter_multilayer-perceptrons/numerical-stability-and-init.html)讨论对称性与初始化，[Glorot和Bengio的2010年论文第4.2.1节](https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf#page=5)在线性化模型下研究尺度。先读[多层感知机](/zh/wiki/multilayer-perceptron/)和[梯度下降](/zh/wiki/gradient-descent/)。
