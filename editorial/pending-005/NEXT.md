# 后续四主题：最大熵与图模型

2026-09-06准备。当前正式内容242主题/484正文，以下均未写完、未计入正文或审校数。

| 主题 | 已定位的来源与核验范围 | 拟做的原创算例 |
|---|---|---|
| maximum-entropy | [Jaynes1957原论文扫描](https://wwwusers.ts.infn.it/~milotti/Didattica/Bayes/pdfs/Jaynes_1957a.pdf)已取得11页PDF入口，但没有可抽取文本，需看扫描页核验推导；[APS书目](https://journals.aps.org/pr/abstract/10.1103/PhysRev.106.620)显示1957-05-15、106卷620页 | 支持0/1/2，均值10/7；精确候选(1,2,4)/7，以KL差证明全局最大，比较可行端点；数值求解需明确均值边界与括区 |
| bayesian-networks | [Deep Learning第16.2.1节](https://www.deeplearningbook.org/contents/graphical_models.html)已读DAG局部条件分布乘積式16.1，后续需补d-separation原始课程来源 | 二元三节点合流模型，精确枚举，比较未观察/观察共同结果时的相关；不把有向边直接当因果 |
| markov-random-fields | [Shalizi2020讲义](https://stat.cmu.edu/~cshalizi/dst/20/lectures/22/lecture-22.html)已定位192行页面；[Deep Learning第16.2.2节](https://www.deeplearningbook.org/contents/graphical_models.html)可作另一入口，具体定理仍需核对 | 三二元节点正势链，计算配分函数与条件独立；区分未归一化势和概率，说明正性条件 |
| factor-graphs | [Kschischang/Frey/Loeliger2001作者机构PDF](https://www.isiweb.ee.ethz.ch/papers/arch/aloe-2001-1.pdf)已定位22页、可抽取文本；标题页与消息更新段落待详细核验 | 独立于正文枚举的树上sum-product，对照完整联合边缘；变量和因子分开、空邻域乘积为1、非法循环输入不冒称树算法 |

下一步：逐篇来源定位→完整两语稿与对应四道练习→约四项有效测试→严格公式渲染→统一出版与浏览器回归。四主题之后，还需belief-propagation、expectation-maximization、markov-chains、mcmc完成第5批50/50；完整百科目标不变。

2026-09-06后续更新：上表四主题现已正式出版，累计246主题/492正文。Jaynes扫描已实际查看印刷页620–623，核对标题、收稿/发表日期区别及第2节方程；树消息已与显式联合枚举核对。原准备记录保留追溯。下一步为belief-propagation、expectation-maximization、markov-chains、mcmc，仍未计入完成数。

本批最后四篇的计算安排（待实现，非验收结果）：

- belief-propagation：沿用已核对的2001因子图原论文第II/V节；比较树上的精确消息与有环同步迭代，用穷举参照检查“数值收敛不等于正确”，不将有限轮运行当一般收敛证明。
- expectation-maximization：复查仓库既有dempster-laird-rubin-em-1977原论文；另读[Stanford一般EM讲义](https://see.stanford.edu/materials/aimlcs229/cs229-notes8.pdf)，目前仅定位，待读。用固定成分分布、待估混合权重的小模型展示后验责任度、下界与似然变化，避免与已有高斯混合正文重复。
- markov-chains：二状态精确矩阵递推、平稳分布与闭式收敛；同时给出恒等矩阵的多平稳分布和周期翻转的反例，分开不可约、周期与收敛条件。
- mcmc：有限三状态非对称提议，构造含Hastings比的精确转移矩阵，逐项核对详细平衡，再运行固定种子采样；实际频数与理论概率分开，不把烧入长度或单链外观当收敛保证。[Aldous/Fill第11.2节](https://www.stat.berkeley.edu/~aldous/RWG/Book_Ralph/Ch11.S2.html)目前仅定位，待核对适用提议条件。

2026-09-06完成更新：上述四篇已正式出版，第5批50/50；全站250主题/500正文。一般EM讲义、Aldous/Fill马尔可夫与MH段落、Hastings1970原论文均已实读相关段落。Dempster原扫描复查39物理页与第3节；MERL报告封面2001-11、内页最终稿2002-01，正文文本编码损坏，限定引用封面摘要的Bethe固定点关系，没有冒称全文推导已核验。下一步执行docs/batches/006.json。
