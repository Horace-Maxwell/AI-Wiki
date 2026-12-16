<h2 id="intuition">限制信号时，先说清是哪种范数</h2>

梯度向量(3,4)的欧氏范数是5。要保持方向不变并把整体范数限制到2，需要把两个分量都乘以2/5，得到(1.2,1.6)。如果改为把每个坐标分别裁到[−2,2]，结果则是(2,2)，范数为√8，方向也改变了。这是两种不同的操作。

[Pascanu、Mikolov和Bengio的2013年论文第3.2节算法1](https://proceedings.mlr.press/v28/pascanu13.pdf#page=6)在范数超过阈值时进行整体缩放，固定的[PyTorch2.8 clip_grad_norm_文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.utils.clip_grad_norm_.html)则把一种范数定义在传入参数集合的梯度上。本篇实现独立的纯列表操作，借助这些定义说清范数的作用范围。

先读[向量范数](/zh/wiki/norms/)与[梯度爆炸](/zh/wiki/exploding-gradients/)。裁剪能限制有限梯度，不能重建已经被非有限算术丢掉的信息。
