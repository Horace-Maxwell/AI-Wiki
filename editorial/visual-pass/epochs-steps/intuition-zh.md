<h2 id="intuition">读了一批，不一定更新一次</h2>

日志只写“两轮训练，批量大小四”，仍不足以知道参数更新了多少次。数据集可能有短尾批量，梯度可能跨多批累积，epoch边界还可能执行或丢弃未满的累积窗口。

对有限数据集，epoch通常指在所选采样器下计划遍历一轮；微批量是一次共同求值的数据组；优化器step是一次应用参数更新规则。哪怕在微型单进程循环中，这三个计数也会不同。

固定的[PyTorch2.8数据加载文档](https://docs.pytorch.org/docs/2.8/data.html)区分采样顺序、分批与`drop_last`。[《深度学习》第8.3.1节算法8.1](https://www.deeplearningbook.org/contents/optimization.html)把梯度估计与应用更新分开。下面的完整循环记录三个计数，并真正执行有理数更新。
