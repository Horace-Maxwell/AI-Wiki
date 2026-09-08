# 010ab：Word2vec、GloVe、fastText的限定方法核读

2026-09-08访问，事实截点仍为2026-09-04。下载URL、字节数与SHA见source-downloads-010ab.json（17项）、source-downloads-010ab-extra.json（densematrix.cc）、source-downloads-010ab-classifier.json（分类论文）。原材料缓存于/private/tmp/aiwiki-word-vectors-010ab，不在仓库分发；程序和测试另行原创，未编译或运行任何上游代码。

## 论文

- [Word2vec架构论文v3](https://arxiv.org/pdf/1301.3781v3)：2013-01-16首次提交，2013-09-07为v3修订。实际读本地布局文本190—233行的§3、§3.1、§3.2：共享平均投影CBOW、中心词预测附近词的skip-gram，以及随机窗口描述。性能语句只是作者报告，未作为本项目实验结果。未通读性能比较。
- [Word2vec扩展论文v1](https://arxiv.org/pdf/1310.4546v1)：2013-10-16。实读布局文本中§2的目标/双词向量/softmax、§2.1树路径及§2.2负采样（本轮多次分段读取52—203、158—209、207—245）；实际查看PDF第3页核式2—4。噪声分布U^(3/4)与NCE区别已读；§2.3初段和公式只是定位，不能声称完整核查所有子采样实现或短语算法。不可照抄论文对树深的简略界限；正文若展开，需明确平均和最坏深度的计算口径。
- [GloVe原论文](https://aclanthology.org/D14-1162.pdf)：EMNLP2014，1532—1543。实读布局文本119—164行的共现概率比动机（前次长输出曾截断，后续分段重读），165—255行的对数、偏置、加权平方目标及权重函数；实际查看PDF第4页（印刷1535）核式7—9。另读466—495行中两套向量及W+W̃导出选择。未采用原表语料数字、稀疏率或性能比较作为本项目事实；原型使用自己的例子。目标只对正共现处理log，不把零共现解释成观测到log(1)目标。
- [子词词向量论文](https://aclanthology.org/Q17-1010.pdf)：TACL5，2017，135—146。实读§3.1—3.2及§4.2—4.3相关布局文本（65—215大段返回中主要方法可见，后又单独读取187—217的优化及采样设置），实际查看第3页（印刷137）的二元目标、边界符、字符n-gram和求和得分。文中负样本按unigram平方根抽样，不是Word2vec的3/4次方。只将这一点及随机窗口等作为作者实验设置，不宣称其普遍最优或复现多语言成绩。没有核实2016预印本与本期刊版的全部差异。
- [Bag of Tricks分类论文](https://aclanthology.org/E17-2068.pdf)：EACL2017短文427—431，作者Armand Joulin、Edouard Grave、Piotr Bojanowski、Tomas Mikolov。阅读入口元数据及布局文本19—103中的方法部分，随后单独读43—86以补先前输出截断：平均词/词n-gram特征、低秩线性分类、类别softmax、词n-gram哈希。它与上一项的字符子词无监督目标不同。此项用于后续正文区分同名工具的两个用途；没有实现分类器或复现摘要速度。

文本是双栏布局提取，以上范围不代表逐行精读无关实验表；公式以实际查看的三张PDF页图辅助核对。公开论文中被观察到的假设、作者报告和本项目独立小模型计算必须分别标明。

## 作者仓库固定提交

通过GitHub API查截点前提交，并核对树中的实际文件路径：

| 仓库 | 固定提交 | 提交时间（UTC） | 根许可证 |
|---|---|---|---|
| tmikolov/word2vec | 20c129af10659f7c50e86e3be406df663beff438 | 2017-07-16T22:46:08Z | Apache-2.0 |
| stanfordnlp/GloVe | 52f7dbc512be3f72e9c11e7cbb19dfdfa4651e9c | 2025-07-27T18:05:09Z | Apache-2.0 |
| facebookresearch/fastText | 1142dc4c4ecbc19cc16eee5cdd28472e689267e6 | 2024-03-13T15:16:33Z | MIT |

只核根LICENSE身份和相关声明，不借此认证所有数据/预训练权重的许可。没有下载预训练向量或运行README脚本。

### Word2vec

[固定word2vec.c](https://github.com/tmikolov/word2vec/blob/20c129af10659f7c50e86e3be406df663beff438/word2vec.c)：43—67行的0.75噪声表；432—496行的随机窗口、CBOW平均投影、负采样及回传。负样本命中正目标时跳过该次循环，不能把它描述为与“重抽到固定k个不同于正目标的样本”完全相同。代码中平均投影后的输入更新没有再次除cw；本文原型选择对明确平均目标求严格链式梯度，不宣称复刻该优化器。只检索定位了输出syn0行与其他训练段，未运行或完整审计C程序。README前19行确认作者工具的CBOW/SG及选项。

### GloVe

[固定glove.c](https://github.com/stanfordnlp/GloVe/blob/52f7dbc512be3f72e9c11e7cbb19dfdfa4651e9c/src/glove.c)：186—234行包含独立词/上下文表和偏置、0.5倍加权平方代价、梯度剪裁及自适应更新。不能把2025快照直接称为原始2014训练代码。本项目只复核目标形式，采用全批次回溯下降，不声称AdaGrad/Hogwild等价。

[固定cooccur.c](https://github.com/stanfordnlp/GloVe/blob/52f7dbc512be3f72e9c11e7cbb19dfdfa4651e9c/src/cooccur.c)：305—350行的行边界重置、左窗口、距离倒数和对称计数。该代码跳过OOV词；本项目原型没有词表剪枝，方向性选项按自己的“当前词行/左上下文列”定义，不冒充完全相同的文件格式。README前20行含作者项目/论文链接及新向量公告，没有复核那些新语料、速度或权重许可细节。

### fastText

[固定dictionary.cc](https://github.com/facebookresearch/fastText/blob/1142dc4c4ecbc19cc16eee5cdd28472e689267e6/src/dictionary.cc)：75—120行的已知词/未见词分支和独立全词索引；160—210行的带符号字节兼容哈希、UTF-8起始边界、n-gram循环、跳过单独边界符及初始化。原型在合法Unicode标量字符串上按码点切分，再按固定代码的signed-byte兼容方式哈希；不冒充完整分词器、非法UTF-8或量化词典支持。重复n-gram及哈希碰撞保留重复贡献。

[固定model.cc](https://github.com/facebookresearch/fastText/blob/1142dc4c4ecbc19cc16eee5cdd28472e689267e6/src/model.cc)：35—92行，隐藏向量使用平均行、输入梯度是否归一化由标志控制。[固定fasttext.cc](https://github.com/facebookresearch/fastText/blob/1142dc4c4ecbc19cc16eee5cdd28472e689267e6/src/fasttext.cc)：100—125行导出词向量取平均；754—772行只有监督模式设置normalizeGradient=true。[固定densematrix.cc](https://github.com/facebookresearch/fastText/blob/1142dc4c4ecbc19cc16eee5cdd28472e689267e6/src/densematrix.cc)：173—237行核SIMD和普通路径都在求和后乘1/行数。不要只凭函数名推断运算。

[固定loss.cc](https://github.com/facebookresearch/fastText/blob/1142dc4c4ecbc19cc16eee5cdd28472e689267e6/src/loss.cc)：125—195行中负采样构造使用0.5次方，目标命中时重抽。原型用显式平方根分布和固定噪声事件，不复制有限大采样表、近似sigmoid或异步更新。本项目主训练明确采用论文式sum，另提供严格链式mean及mean导出；既不把求和/平均混为同一得分，也不宣称复刻固定代码的无监督输入梯度缩放。

## 原型与剩余工作

preflight-010ab中三程序和60项检查已完成，NumPy1.26.4/Python3.12.4。检查逐项执行梯度有限差分、已知小结果、重复索引累积、固定目标下降及边界。没有新MDX、翻译、图、冻结、生产登记或语义质量基准。下一步写完整双语正文；Word2vec还需明确层次softmax和NCE的适用范围，fastText要区分子词向量与监督分类，不能把主实验范围当作整个主题范围。
