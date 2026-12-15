<h2 id="intuition">删掉一个特征，再补偿它缺席的概率</h2>

两个特征分别贡献+2和−2，合起来恰好抵消。如果各自独立地以一半概率缺席，预测有时会明显偏正，有时明显偏负。平均预测没变，不代表额外的不确定性消失了；平方损失会把它算进去。

Dropout在训练中插入随机掩码。[2014年论文第1、4节](https://jmlr.org/papers/volume15/srivastava14a/srivastava14a.pdf)描述独立保留单元，并在所得子网络之间共享参数。基本约定是在推理时缩放输出权重。固定的[PyTorch 2.8 Dropout文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.Dropout.html)则在训练时放大保留下来的激活，使评估阶段的Dropout操作成为恒等映射。

本篇采用后一种约定，即反向缩放Dropout。为避开常见符号混淆，q始终表示**保留概率**；PyTorch参数p是丢弃概率，因此p=1−q，而原论文用p表示保留概率。
