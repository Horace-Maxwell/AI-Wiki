<h2 id="intuition">相同准确率，可以掩盖不同概率错误</h2>

两个二分类模型对同一个正例都判对了，但分别给出 0.51 和 0.99 的概率。零一准确率把两者记成同样正确；二元交叉熵（BCE）则会区分模型给真实结果分了多少概率，并对自信的错判强烈惩罚。

BCE 可以是训练目标，也可以是对概率敏感的评测量。它不同于分类准确率、决策阈值或成本矩阵。[《深度学习》第6.2.2.2节](https://www.deeplearningbook.org/contents/mlp.html)推导伯努利输出损失，固定的[PyTorch2.8 BCEWithLogitsLoss文档](https://docs.pytorch.org/docs/2.8/generated/torch.nn.BCEWithLogitsLoss.html)规定 logit 输入、正类加权与归约语义。下面使用独立标准库程序，没有执行PyTorch。

先读[伯努利与二项分布](/zh/wiki/bernoulli-binomial/)以及[sigmoid与tanh](/zh/wiki/sigmoid-tanh/)。本篇集中解释损失估计什么、加权改变什么，不重复激活篇的饱和比较。
