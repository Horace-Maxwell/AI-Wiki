# 012a：PixelCNN、VAE、ELBO与重参数化研究检查

2026-09-13；单一AI作者限定来源核读与原创计算自查，不是人工或独立同行评审。基线de674a3caef26b5cecbb02e713ece82d24f426bb。出版数仍为550主题/1100篇；本记录没有把原型算作正文。发现阶段原记录discovery-012a.md保留，不追溯改成全文研究。

## 四题的独立教学目标

| 稳定ID | 本题要解决的问题 | 相邻题不重复的范围 | 本组来源 |
|---|---|---|---|
| pixelcnn | 怎样保证预测一个像素时看不到答案，为什么有限掩码存在盲区？ | 具体空间掩码、逐像素采样；一般链式分解已在autoregressive-models | PixelRNN论文§3.4–3.5；Conditional PixelCNN§2.1–2.2；固定PixelCNN++代码仅供变体比较 |
| variational-autoencoders | 编码器怎样与概率解码器共同训练，生成分布和重建均值有何区别？ | 完整六参数模型、似然单位、摊销后验；不把ELBO推导重复算一题 | AEVB§2–3；PyTorch VAE示例 |
| elbo | 下界在哪里、差距是什么、一次采样值为什么可能越界？ | 离散/连续可手算模型、支持集和KL方向；不要求VAE网络 | AEVB§2.2–2.3；Rezende v1§4.1 |
| reparameterization | 怎么对采样分布参数求梯度，怎样验证估计量？ | 路径导数/得分函数、方差、基线偏差、离散阈值反例 | AEVB§2.3–2.4；Rezende v1§3 |

四ID均来自正式第12批清单；发布登记时仍须查实际先修ID及状态，不据本文生成不存在的文章跳转。

## 原始资料与真实读取范围

下载入口、访问时间、字节及SHA分别在source-downloads-012a.json、page-downloads-012a.json、github-sources-012a.json、github-files-012a.json。输入在research-inputs-012a/；缓存/private/tmp/aiwiki-variational-012a。临时全文不作为仓库唯一研究依据：以下定位、推导、原创代码和校验结果全部入库；原文可按固定URL与哈希核对。未把原论文图像复制进发布站点。

1. Aäron van den Oord、Nal Kalchbrenner、Koray Kavukcuoglu，[Pixel Recurrent Neural Networks](https://proceedings.mlr.press/v48/oord16.html)，PMLR48:1747–1756，2016。核读§3.4掩码、§3.5卷积模型与Table1架构附近；实际查看物理PDF第4页。A/B掩码需要区分空间位置和RGB通道；不能把“所有中心权重为零”套在整个RGB模型。第一个A层阻断当前待预测通道，后续B层可读取不含该答案的同位隐藏特征。论文网络使用7×7首层与3×3后续层；本组3×3双层二值原型为教学简化。未复现论文图像实验，不引用其指标作本项目成绩。
2. 同一第一作者等六人，[Conditional Image Generation with PixelCNN Decoders v2](https://arxiv.org/abs/1606.05328v2)。首投2016-06-16，v2为2016-06-18，不能混作同一日期。核读§2自回归说明、§2.1门控、§2.2盲区；实际查看PDF第3页。门控为tanh与sigmoid的逐元素积；双栈分别处理上方行与当前行左侧，垂直到水平传递；反向连接可能泄漏未来。第3页同时见§2.3条件分解开头，但未核完整条件实验。原型没有实现门控、双栈或条件标签，不冒充其复现。
3. Diederik P. Kingma、Max Welling，[Auto-Encoding Variational Bayes v11](https://arxiv.org/abs/1312.6114v11)。首投2013-12-20；所读修订v11为2022-12-10。核读§2.2式1–3、§2.3式4–8/Algorithm1、§2.4位置尺度变换与§3式9–10；实际查看PDF第3、5页。区分期望下界、单次/多次采样估计、数据集求和与minibatch缩放；高斯编码器输出均值和尺度，logvar实现须取exp(logvar/2)得到标准差。仅核这些方法段落；未审整份附录、实验或全部修订差异。
4. Danilo Jimenez Rezende、Shakir Mohamed、Daan Wierstra，[arXiv:1401.4082v1](https://arxiv.org/abs/1401.4082v1)，2014-01-16。所读v1 PDF实际题名为“Stochastic Back-propagation and Variational Inference in Deep Latent Gaussian Models”；[正式PMLR32(2):1278–1286页面](https://proceedings.mlr.press/v32/rezende14.html)题名为“Stochastic Backpropagation and Approximate Inference in Deep Generative Models”。这里不把旧PDF当最终论文全文。摘要入口显示v3文件超过25MB缓存上限，事先选v1；没有一次v3下载失败。核读v1§3高斯求导与坐标变换、PDF第3页§4.1下界开头；实际查看该页。式11矩阵导数转置依赖约定，本项目只用直接分量链式法则，不照搬OCR转置。未读全附录证明或复现实验。

实际查看五张PDF页图：pixelrnn-2016-p4、pixelcnn-conditional-v2-p3、aevb-v11-p3、aevb-v11-p5、stochastic-backprop-v1-p3；检查的是公式与方法排版，不是本项目页面视觉验收。

## 固定GitHub材料：借鉴点与缺口

- [openai/pixel-cnn](https://github.com/openai/pixel-cnn/tree/bbc15688dd37934a12c2759cf2b34975e15901d9)，提交bbc15688dd37934a12c2759cf2b34975e15901d9，2020-01-28。这是PixelCNN++实现。实际读README开头、pixel_cnn_pp/nn.py第300–329行位移/补边函数、model.py第1–63行双路结构；没有把搜到的loss函数行号称为已读实现。许可证第1–27行声明同时采用MIT与Apache2.0，并含MIT正文；Apache全文未逐条审读，本阶段只链接、不复制上游代码或运行训练。不采纳README性能自述为本项目复现结果。
- [pytorch/examples VAE](https://github.com/pytorch/examples/tree/acc295dc7b90714f1bf47f06004fc19a7fe235c4/vae)，提交acc295dc7b90714f1bf47f06004fc19a7fe235c4，2025-09-01。实际读vae/README.md、main.py第35–89行及根BSD三条款许可全文。核对编码器双头、exp(0.5*logvar)、随机噪声、BCE与KL均按sum相加。ToTensor输入加BCE并不自动证明观测是二值；对于分数灰度目标，BCE可解释为软标签交叉熵，不能当作连续灰度的Bernoulli概率密度。本组明确用高斯实值观测，避免偷换。未运行上游训练、安装依赖或下载MNIST/权重。
- 文件清单第一次含不合规范的本地ID，缓存器在发请求前拒绝。files-initial.json和manifest-correction.md保留；仅改ID大小写/连字符，仓库SHA和远程路径不变。

## 原创实现与检查边界

preflight-012a/包含四个独立NumPy程序、64项unittest、精确输出JSON和推导derivations.md。全部程序只用标准库与NumPy，无模型API、外部数据或训练框架。

| 程序 | 实际计算 | 独立验证与边界 |
|---|---|---|
| pixelcnn.py | 2×3二值图的A卷积→tanh→B卷积→tanh→1×1头；61存储参数，其中26掩码槽始终无效，35有效标量；64状态精确分布训练和祖先采样 | 全61参数有限差分；64图逐位翻转检验所有当前/早期预测不变；独立标量卷积；归一化、零模型、熵下界、盲区及错误输入 |
| vae.py | 六标量线性高斯编码/解码模型；默认±1二节点积分对当前二次损失精确，另有固定种子MC演示 | 全6参数默认/固定噪声有限差分；独立解析ELBO与真实边缘/后验；batch均值尺度、训练和边界 |
| elbo.py | 离散联合质量与q；可解析高斯后验；紧/松界、缺失支持与不可能潜变量 | 手算log(.4)/log(.5)/log(1.25)；24点积分；KL差距网格、单次采样反例、零证据与非有限输入 |
| reparameterization.py | 高斯二次函数路径/得分梯度与固定基线；Bernoulli阈值反例和同批均值基线 | 手推正态矩与16点积分比较均值/方差；共同噪声差分；离散2次采样穷举偏差；参数/样本边界 |

PixelCNN训练400步，交叉熵4.185528→2.718718 nats/image，目标熵2.710494；末值0.653713 bits/pixel，64状态质量和约1。VAE训练1200步，精确负ELBO3.465322→1.691041，真实边缘NLL1.690697，后验KL0.000343866；仍有非零差距，未宣称达到全局最优。一次32样本/观测MC值为1.672002，低于真实NLL，符合“随机估计不逐次保证界”的反例。以上均为原创合成教学设置，不是自然图像/论文实验成绩。

PixelCNN首次JSON输出遇到numpy.int64坐标序列化错误；initial-failure/保留原程序和实际堆栈。仅把输出坐标显式转Python int，数值算法不变；当前64检查中包含可序列化验证。64项结果及程序输出将由validate-variational-prototypes.py复算并绑定SHA；不能把过去日志用于修改后的文件。

## 下一阶段

四题完整双语正文、每题独立练习与解释答案、公式对齐、真实代码块、计算图；完成生产schema/MDX/文案与正式路径候选验证后才冻结。本组尚无正文、图或正式Source登记，不增加550/1100。当前不需重建站点或打开新预览标签。完整目标仍缺450主题、900篇、200篇实质论文导读及配套深化。
