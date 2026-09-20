# 013d：指令微调与参数高效适配六题

instruction-tuning、supervised-finetuning、lora、qlora、adapters、prompt-tuning，按第13批顺序。来源入口见research-inputs-013d；下载与固定GitHub提交结果另见pdf-downloads-013d.json及github-sources-013d.json。网页搜索只用于发现论文地址，摘要与下载不算方法核读；当前尚未实际查看方法页或上游正文。

| 主题 | 独立目标与计划核查 | 主要资料 |
|---|---|---|
| instruction-tuning | 自然语言任务条件、多任务覆盖与未见任务评测；与SFT训练机制分工 | FLAN v1、T0 v1 |
| supervised-finetuning | 条件似然、response mask、token/样本权重、训练/验证划分；不把SFT当RLHF | InstructGPT v1、FLAN v1 |
| lora | 低秩增量、梯度/初始化、合并条件、参数和激活成本分别计算 | LoRA v2、Houlsby适配器 |
| qlora | 冻结量化基座、低秩更新、NF4/双重量化/分页优化器各自作用；教学实现不冒充GPU库 | QLoRA v1、LoRA v2 |
| adapters | 瓶颈残差模块的插入位置、非线性、任务参数与延迟；不能当任意可合并LoRA | Houlsby ICML2019、LoRA v2 |
| prompt-tuning | 输入软提示、梯度通过冻结模型、位置和容量限制；与每层prefix及离散提示区分 | Lester EMNLP2021、Li/Liang ACL2021 |

原文核读后再确定原创可运行小例、双语推导和四题练习。每题至少两项支持实际论点的来源。InstructGPT精确URL已有Source `ouyang-instructgpt-2022-v1`，必须精确保留该对象（含旧accessed与undefined note），新读取位置写入review locator，不造同URL新对象。

GitHub选择作者项目microsoft/LoRA、artidoro/qlora、google-research/prompt-tuning、google-research/FLAN。固定事实截点前最后提交，README/许可证仅缓存，不执行上游脚本；许可尚待实际阅读。材料缓存位于/private/tmp/aiwiki-finetuning-013d，可按清单恢复。
