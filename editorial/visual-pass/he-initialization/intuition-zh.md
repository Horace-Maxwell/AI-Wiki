<h2 id="intuition">ReLU丢掉一半平方信号，不是一半方差</h2>

预激活关于零对称时，正负两侧的分布相同。ReLU去掉负侧，因此输出平方保留了预激活二阶矩的一半。但输出不再为零均值，而是有了正均值，所以它的方差小于二阶矩。把这两个量混为一谈，就看不清He初始化里因子2的来由。

[He等人的ICCV2015论文第2.2节](https://www.cv-foundation.org/openaccess/content_iccv_2015/papers/He_Delving_Deep_into_ICCV_2015_paper.pdf#page=4)明确区分了平方的期望与方差，[Glorot和Bengio的2010年论文第4.2.1节](https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf#page=5)给出了线性化对比。建议先读[ReLU](/zh/wiki/relu/)、[期望与方差](/zh/wiki/expectation-variance/)和[Xavier初始化](/zh/wiki/xavier-initialization/)。
