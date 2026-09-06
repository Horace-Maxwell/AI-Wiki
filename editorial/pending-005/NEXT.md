# 后续四主题：最大熵与图模型

2026-09-06准备。当前正式内容242主题/484正文，以下均未写完、未计入正文或审校数。

| 主题 | 已定位的来源与核验范围 | 拟做的原创算例 |
|---|---|---|
| maximum-entropy | [Jaynes1957原论文扫描](https://wwwusers.ts.infn.it/~milotti/Didattica/Bayes/pdfs/Jaynes_1957a.pdf)已取得11页PDF入口，但没有可抽取文本，需看扫描页核验推导；[APS书目](https://journals.aps.org/pr/abstract/10.1103/PhysRev.106.620)显示1957-05-15、106卷620页 | 支持0/1/2，均值10/7；精确候选(1,2,4)/7，以KL差证明全局最大，比较可行端点；数值求解需明确均值边界与括区 |
| bayesian-networks | [Deep Learning第16.2.1节](https://www.deeplearningbook.org/contents/graphical_models.html)已读DAG局部条件分布乘積式16.1，后续需补d-separation原始课程来源 | 二元三节点合流模型，精确枚举，比较未观察/观察共同结果时的相关；不把有向边直接当因果 |
| markov-random-fields | [Shalizi2020讲义](https://stat.cmu.edu/~cshalizi/dst/20/lectures/22/lecture-22.html)已定位192行页面；[Deep Learning第16.2.2节](https://www.deeplearningbook.org/contents/graphical_models.html)可作另一入口，具体定理仍需核对 | 三二元节点正势链，计算配分函数与条件独立；区分未归一化势和概率，说明正性条件 |
| factor-graphs | [Kschischang/Frey/Loeliger2001作者机构PDF](https://www.isiweb.ee.ethz.ch/papers/arch/aloe-2001-1.pdf)已定位22页、可抽取文本；标题页与消息更新段落待详细核验 | 独立于正文枚举的树上sum-product，对照完整联合边缘；变量和因子分开、空邻域乘积为1、非法循环输入不冒称树算法 |

下一步：逐篇来源定位→完整两语稿与对应四道练习→约四项有效测试→严格公式渲染→统一出版与浏览器回归。四主题之后，还需belief-propagation、expectation-maximization、markov-chains、mcmc完成第5批50/50；完整百科目标不变。
