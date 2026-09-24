# 015a：四种DQN扩展研究

2026-09-23；基线40cbec15be580db631034251963d087fcea7f05c。单AI作者查读，尚无正文或新增出版；生产700题/1400篇。事实截点2026-09-04。下载、版本和SHA在research-inputs-015a，PDF/源码仅临时缓存，不再分发原文或原图。

## 主题—来源—独立问题

| 主题 | 核读来源 | 借鉴与本篇边界 |
|---|---|---|
| double-dqn | Double Q2010 PDF2—4；Double DQN2015v3 PDF2、4；Rainbow2017v1 PDF2 | 选择/评价分离、2010随机分开更新的表格算法与2015延迟目标副本不同；不把独立估计器结论无条件套在相关网络上。 |
| dueling-dqn | Wang2016 PDF2—5；Rainbow PDF3 | 一个Q网络、价值/优势两分支及式9均值聚合；结构与更新规则分开，原始A仍有公共平移自由度。 |
| prioritized-replay | Schaul2016v4 PDF3—5；Rainbow PDF2—3；Dopamine固定sum-tree | TD误差仅是学习潜力代理；概率、抽样支持、IS权重与归一化各自解释，不把优先抽样说成保证都访问。 |
| distributional-rl | Bellemare2017 PDF2—3、4左栏、5—6；Rainbow PDF3 | 回报分布不是环境参数后验；主实现聚焦等距分类支持/投影/交叉熵，分位数等后续变体只列未核扩展。 |

## 版本与原文范围

- [Double Q-learning](https://papers.neurips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf)，NIPS2010。实际读PDF2—4含独立双估计讨论、Lemma1和算法叙述。其独立且无偏的评价估计器是选择后期望比较的条件；Lemma的单独文字不能脱离前段假设。未读PDF5之后完整收敛证明或复现基准。
- [Double DQN](https://arxiv.org/pdf/1509.06461v3)：初稿2015-09-22，本次v3为2015-12-08；元数据标AAAI2016，不把2015版本日期当会议日期。PDF2全文、4全文及图2实看：在线网络argmax、目标网络评价，保持原周期复制；作者明确两者未完全解耦。PDF2的等真值/误差和为零下界只记录条件，不当一般环境定理。未读附录证明或核成绩表、未复现Atari。
- [Dueling](https://proceedings.mlr.press/v48/wangf16.pdf)，ICML2016 PMLR48:1995—2003。PDF2—4文本、5前5500字符并实看整页（含式9和走廊设置）。式7的V+c、A−c不辨识；式9令V等于动作Q的算术均值，中心化A均值为零，但原始A仍能整体平移，不能说所有参数唯一，也不自动是Vπ或maxQ。论文明确式9改变原V/A语义。未审计后面结果表或论文优势图的归因方法。PDF3梯度记号沿用target−Q；教学损失自行求导并作有限差分。
- [PER](https://arxiv.org/pdf/1511.05952v4)：初稿2015-11-18，v4为2016-02-25、正文标ICLR2016。读PDF3—5；实看5。式1正优先级p、alpha0均匀；比例|TD|+epsilon与排名倒数分开；Algorithm1行12省略epsilon，教学程序按正文保留正epsilon。beta1原始权重1/(nP)无偏恢复固定缓存均匀梯度；全缓存最大权重归一化是固定尺度，不是完全相等的原梯度；按随机批最大值再归一化不同，不能沿用同一证明。原文“max priority让所有经验至少见一次”只能作为动机，有限时间/覆盖前抽样并无必然访问保证。没有复现Blind Cliffwalk/Atari或读取附录所有工程近似。
- [Categorical distributional RL](https://proceedings.mlr.press/v70/bellemare17a/bellemare17a.pdf)，ICML2017 PMLR70:449—458。读PDF2—3、4左栏、5—6，实看6。固定策略的Wasserstein收缩要保留gamma<1、矩有界等条件；控制算子不继承同一收缩，后文证明未核。算法主张为固定等距支持、按均值选动作、目标分布投影、交叉熵；不是参数后验。PDF6式7三角基在整数网格点保留全部质量，但Algorithm1若l=u，两行增量均为零，必须显式处理相等端点；教学实现用邻接权重(1−fraction,fraction)，端点质量只保留一次。未核分数表/完整消融，C51之51是原配置，不要求教学必须51原子。
- [Rainbow](https://arxiv.org/pdf/1710.02298v1)：2017-10-06v1，自述AAAI2018审稿中，不冒充核读最终2018字节。读PDF2—3：双估计、优先回放、dueling均值、分布softmax及集成多步目标。Rainbow集成的分布回放优先级用KL损失，不能全部叫TD-error PER。未核后续集成架构细节/榜单/消融，也不声称玩具例复现六项组合。

## GitHub与许可

Google Dopamine固定提交`5873f5494ee0c2d7c016d0ab2ad530354fec59d0`，2026-03-24，按事实截点前API查询。读README1—90（小而可实验/可复现、支持算法与安装段，仅参考原则、不执行安装）；LICENSE1—15、87—124（Apache2.0身份/再分发段）；完整164行`dopamine/jax/replay_memory/sum_tree.py`。

树的实际query使用半开区间[0,root)，尽管docstring写闭区间；按代码与逆CDF区间解释。其set对重复索引取首次出现，教学实现可选择另一明确协议，但必须测试，不凭直觉累加多次delta破坏树。上游有max_recorded_priority，不等于当前缓存最大值。这里只校准边界/协议与教学组织，未执行/复制上游，没有对整个框架或其他agent做正确性审计。

## 原创例子与待办

Double DQN计划用精确枚举的噪声最大值、独立评价与相关评价反例，加真正小网络目标更新；dueling用共享tanh编码器两分支，检查全梯度、raw优势平移和单动作退化；PER用独立标量树/有限缓存，检查前缀边界、重复索引、原始与归一化权重；分类分布用5原子教学投影，比较同均值异方差、终止、支持截断和交叉熵梯度。

四题均仍需完整双语、至少两项支持具体论点的来源、四组解释习题、实际MDX/图/正式候选/页面验收。本文不是审校通过凭证；版本/页码实读范围不会因程序通过而扩充。
