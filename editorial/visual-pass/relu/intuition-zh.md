<h2 id="intuition">一个单元何时不再响应训练数据</h2>

假设一个单元应该预测 1，但它的预激活值是 −1。使用 ReLU 时，输出为 0，局部输入斜率也为 0。损失可以要求“把输出提高”，激活却没有向偏置传递梯度。这是 ReLU 死亡的一种机制：单元对所有相关训练输入都停留在不活跃一侧。

“死亡”描述的是输入和更新过程，不是单个负数。某个样本上不活跃的单元，在另一个样本上可能活跃。其他参数、变化的上游特征、动量或不同更新规则都可能移动它。本例特意只训练固定输入单元的偏置，使这个障碍可以被严格追踪。

[《深度学习》第6.3—6.3.1节](https://www.deeplearningbook.org/contents/mlp.html)讨论整流单元与导数约定。[He等人的ICCV2015论文第2.1节](https://www.cv-foundation.org/openaccess/content_iccv_2015/papers/He_Delving_Deep_into_ICCV_2015_paper.pdf#page=2)定义PReLU与可学习的负侧斜率。先读[人工神经元](/zh/wiki/artificial-neuron/)，再追踪下面的更新。
