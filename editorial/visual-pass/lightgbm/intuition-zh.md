<h2 id="intuition">把下一次分裂用在收益最大的地方</h2>

传感器有八档，编号为 0 到 7，对应修正目标为 0、1、0、1、5、5、9、9。一棵树先把前四档与后四档分开。预算只剩一次分裂，应该处理左侧的小幅波动，还是把右侧的 5 与 9 分开？

按叶生长在现有叶子之间比较可获得的改善，把下一次分裂留给收益最大的地方。LightGBM 把这种生长策略与直方图分裂搜索结合，其 2017 年论文还提出了另外两项减少计算量的技术：基于梯度的单侧采样 GOSS，以及互斥特征捆绑 EFB。[原论文](https://proceedings.neurips.cc/paper/6907-lightgbm-a-highly-efficient-gradient-boosting-decision-tree.pdf)；[LightGBM 4.6.0 功能说明](https://lightgbm.readthedocs.io/en/v4.6.0/Features.html)。

本章程序从调用方给定的分箱构建一棵精确小回归树，比较两种生长顺序，并分别核算 GOSS 与 EFB 的小例子。它不训练 LightGBM 库或完整提升集成。树外层的修正与二阶目标见[梯度提升](/zh/wiki/gradient-boosting/)和 [XGBoost](/zh/wiki/xgboost/)。
