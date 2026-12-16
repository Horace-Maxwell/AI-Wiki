<h2 id="intuition">一个状态，同时接收当前与未来损失</h2>

第三时刻的损失可能依赖第一、第二、第三时刻用过的权重。时间反向传播 BPTT 会沿着展开后的计算把这些路线累加起来；它不会给每个时刻建一套独立的可学习权重，也不会在反向循环刚走到某次使用时就立刻更新。

[《深度学习》第10.2.2节](https://www.deeplearningbook.org/contents/rnn.html)推导了展开 RNN 的反向累积；[Pascanu、Mikolov与Bengio的2013年论文第2.1节](https://proceedings.mlr.press/v28/pascanu13.pdf)分析了让循环训练变难的时间导数乘积。本篇用线性标量递推，通过精确分数核对完整算法，包括故意截断的梯度。
