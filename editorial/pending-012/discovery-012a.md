# 第12批首组发现清单：PixelCNN与变分生成基础

2026-09-13。仅完成公开原始论文入口检索和现有资料定位；尚未锁本组版本、全文核读、编程、写稿或画图。四个主题pixelcnn、variational-autoencoders、elbo、reparameterization均来自docs/batches/012.json，不新增目录计数。

| 入口 | 待核问题 |
|---|---|
| [Pixel Recurrent Neural Networks，PMLR48](https://proceedings.mlr.press/v48/oord16.html) | 原论文里的PixelCNN/PixelRNN分工，掩码A/B、RGB顺序、感受野盲区、条件似然与采样；不能把PixelRNN论文名误写成PixelCNN专属题名 |
| [Conditional Image Generation with PixelCNN Decoders](https://arxiv.org/abs/1606.05328) | 门控/双栈怎样处理盲区，条件输入与采样约束；先锁明确版本再读取，不借当前摘要宣称方法已核 |
| [Auto-Encoding Variational Bayes](https://arxiv.org/abs/1312.6114) | 首投/修订版本、ELBO方向/支持条件、对角高斯KL、路径导数、L样本与minibatch平均、重建项的分布与单位 |
| [CS236 VAE作者讲义](https://deepgenerativemodels.github.io/notes/vae/) | 011o已限定读Representation及ELBO后验差距部分；本组需要继续核梯度/再参数化部分，不把旧范围当全文 |

原理练习拟采用小图像逐像素因果网络、可枚举/解析潜变量后验及小型高斯编码器/解码器，各自独立教学问题明确。ELBO不是VAE的同义重复；再参数化单独比较路径导数与得分函数并检查不能直接用于任意离散变量。先做确切手算/梯度和先修关系，之后完整双语+习题+图+候选与页面验收。

GitHub须优先原作者/维护者实现，读到固定截止日前SHA与许可再借鉴，不先运行未知训练脚本或下载模型。已有MADE/生成基础及011o程序可作为相邻知识，不重复计入主题。所有新实验明确输入范围，不冒充自然图像基准。
