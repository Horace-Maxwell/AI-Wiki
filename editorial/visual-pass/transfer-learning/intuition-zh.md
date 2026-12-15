<h2 id="intuition">源任务的好特征，也可能丢掉目标答案</h2>

用来预测物体宽度的模型，可能学会直接忽略高度。这套表示对另一个宽度相关任务很有帮助，可一旦把它冻结，高度相关任务就可能无解——不管后面的新输出头训练得多好。

迁移学习是把源问题里学到的知识用到目标问题上，复用的可以是样本、表示、参数或关系，不限于下载预训练神经网络。[Pan 与 Yang 综述第2节](https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf#page=2)区分域、任务和源到目标角色。本章集中讨论冻结特征和参数初始化。先读[线性回归](/zh/wiki/linear-regression/)与[梯度下降](/zh/wiki/gradient-descent/)。
