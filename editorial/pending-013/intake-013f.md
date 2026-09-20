# 013f：推理路径、搜索与验证六题

接续chain-of-thought、self-consistency、tree-of-thoughts、test-time-compute、process-supervision、verifiable-rewards。原论文发现入口见research-inputs-013f；下载与GitHub报告只证明缓存，不证明方法阅读。固定首版PDF，登记Source前核对已有来源及实际版本，不沿用最新版摘要的数字或标题。

独立范围：CoT讲中间步骤表示与提示，区分可见解释与忠实性；self-consistency讲答案归并、抽样相关性及预算；ToT讲状态/分支/评估/搜索代价；test-time-compute讲串并行预算分配与任务难度条件；process-supervision讲步骤标签与最终结果标签、标注误差；verifiable-rewards讲可程序检查的结果、验证器覆盖和奖励漏洞。每篇至少两实际核读来源，不能仅用一篇首创论文概括整个领域。

计划用原创可穷举算术任务、路径分布、带预算搜索及显式验证器展示机制；规则程序不能假装真实语言模型推理，采样成功不能当人类思维证明。DeepSeek-R1作者报告不等于本项目复现；公开权重许可、代码和数据许可分别核对。先按共同来源批量核读，再一次完成双语与小程序，统一检查。

缓存目录/private/tmp/aiwiki-reasoning-013f；若缺失按清单重取，不依赖临时目录交付。六题尚未写作，不加生产计数。
