# 第6批续做

首四篇已出版，全站254主题/508正文，第6批4/50。下一组按docs/batches/006.json：semi-supervised-learning、survival-analysis、learning-to-rank、active-learning。

先核验每篇至少两项有效一手资料，选可独立核对的小算例，再写两语、实际执行、绑定SHA、统一构建。尚未完成下一组来源核验，不把目录或来源卡计作文章；继续保留全部旧正文与编辑快照。

已定位但尚待正文核验的下一组来源：

- Zhu/Ghahramani《Learning from Labeled and Unlabeled Data with Label Propagation》，作者托管https://pages.cs.wisc.edu/~jerryzhu/pub/CMU-CALD-02-107.pdf。搜索摘要标June2002，需实读模型与迭代条件，不能把抓取时间当出版日期。拟用带固定标签的链图，解析调和解对照迭代，并展示错误图结构造成负迁移。
- 生存分析可从Stanford STAT331 Kaplan–Meier讲义和ISLR第11章作者官网查起，尚未核验具体原文URL。拟用事件/删失并列时刻的精确乘积极限，注明风险集和同刻处理约定，展示把删失当事件的错误。
- RankNet官方入口https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/。摘要定位MSR-TR-2005-06与August2005，论文会议/报告日期须分别实查。拟从成对logistic损失、分数平移不变性和梯度有限差分入手，与按查询评测分开。
- Settles《Active Learning Literature Survey》作者托管https://burrsettles.com/pub/settles.activelearning.pdf，大学档案https://minds.wisconsin.edu/handle/1793/60660。发现记录2009/TR1648；需实读版本日期与不确定性查询假设。拟用有限阈值假设空间穷举标签查询，比较查询代价与随机选择，不宣称不确定性抽样普遍最优。
