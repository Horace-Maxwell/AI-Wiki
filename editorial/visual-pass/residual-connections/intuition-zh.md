<h2 id="intuition">在已有信号上学习修正</h2>

假设想要的函数几乎就是恒等映射：输入x大体直接通过，只需做一点小改动。残差块把这个起点直接写进结构里：一条路把x传过去，另一条路算出改动量F(x)，最后把两者相加。改动量为零时，输入就会原样保留，学习分支不用从头把它重新拼出来。

[He等人的CVPR 2016论文第3.1—3.2节](https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf)把要学的改动写成H(x)−x，并讨论维度变化时的投影捷径。后来的[恒等映射论文第2节](https://arxiv.org/pdf/1603.05027v3)把跳连本身和加法之后的激活分开看。这很关键：对负数x，ReLU(x+0)不是恒等映射。
