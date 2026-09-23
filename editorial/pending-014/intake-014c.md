# 014c：推荐系统基础六题

下一组六题：recommendation-systems、collaborative-filtering、matrix-factorization-recsys、implicit-feedback、content-based-recommendation、factorization-machines。已有014b冻结与来源保全，不重跑旧生成器。

当前仅来源发现，不是方法核读：

- Koren/Bell/Volinsky 2009，Matrix Factorization Techniques for Recommender Systems；需找作者/大学副本并核原文，搜索曾发现gwern论文副本，但未读取。
- Hu/Koren/Volinsky 2008，作者原PDF：https://yifanhu.net/PUB/cf.pdf 。只看到搜索摘要，尚未下载/核读方法。
- Rendle 2010 Factorization Machines，大学PDF：https://www.ismll.uni-hildesheim.de/pub/pdfs/Rendle2010FM.pdf 。只看到搜索摘要，尚未下载/核读方法。
- Sarwar/Karypis/Konstan/Riedl 2001 item-based CF，会议信息及论文HTML：https://ra.ethz.ch/cdstore/www10/papers/519/sdm2.html 。只发现入口，尚未读方法。

以上论文之外，补内容推荐原始方法/大学教材、总体任务与评估资料；GitHub可校准推荐实践，例如recommenders-team/recommenders、benfred/implicit、RecBole、libFM，但需实际定位公开仓库与固定截点前版本，再读许可/方法。不运行未知脚本，不把星数等同专业质量。

独立问题：概览讲候选/排序/约束与时间切分；协同过滤实现邻域及共同评分的缺失处理；矩阵分解真实拟合偏置/潜因子并验证梯度或ALS；隐式反馈区分偏好与置信、未观察不等于明确负例；内容推荐从可解释物品特征建立用户表示，区分冷启动与过窄推荐；FM推导二阶交互线性计算并训练真实小模型。共用原创小语料与留出评估，但六题不能重复程序换标题。

每题完整双语、至少两项实际支持论点的来源、四类解释答案、真实可运行程序与图。用既有assemble/check-draft-group和出版工具逻辑，按本组实际内容改配置，不照搬旧计数或审校措辞。状态、来源位置和程序简化必须如实记录。

用户新增停止线：Codex账户五小时或每周任一已知窗口余量≤20%时，保存续做并将goal标paused；2026-09-23实际每周余98%，五小时未返回。每批边界或较长工作后重查。目标仍为全部1000题/2000正文及配套；当前661/1322，未达整版完成。
