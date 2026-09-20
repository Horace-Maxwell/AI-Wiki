# 013e：偏好学习与AI反馈五题

按第13批继续rlhf、reward-modeling、dpo、constitutional-ai、rlai-feedback。六原论文及三个GitHub项目入口见research-inputs-013e；缓存结果分别见pdf-downloads-013e.json、github-sources-013e.json。搜索摘要仅作发现线索，下载/抽取不算方法核读。

| 主题 | 独立范围与计划 | 主要原始资料 |
|---|---|---|
| rlhf | 人类偏好→奖励模型→受约束策略改进的闭环；环境轨迹与语言响应差别 | Christiano2017 v1、InstructGPT v1、Stiennon2020 v1 |
| reward-modeling | 成对偏好似然、分数平移不识别、数据冲突/分布外与代理优化 | Christiano2017 v1、Stiennon2020 v1、Gao2022 v1 |
| dpo | KL正则最优策略与隐式奖励变换、偏好逻辑损失、参考分布与数据覆盖条件 | Rafailov2023 v2、InstructGPT v1 |
| constitutional-ai | 原则、批评/修订的监督阶段与AI偏好强化阶段；原则选择和评测局限 | Bai2022 v1、Lee2023 v2 |
| rlai-feedback | AI标注/直接奖励两路径、位置/风格偏差、人与模型评测不能混同 | Lee2023 v2、Bai2022 v1、Gao2022 v1 |

下一步限定核读方法、关键公式与实验条件，避免把搜索摘要中的性能语言直接搬入正文。以有限分布/可穷举策略或真实偏好拟合展示机制；手写评审者必须明示为教学规则，不能伪造真实LLM评分或人类试验。

InstructGPT已有精确Source `ouyang-instructgpt-2022-v1`，且013d新增核读locator，复用必须保留原对象/访问日期，按需要追加实际阅读范围。六新论文是否已有其他版本/同源对象，应在登记前再核对，不能只按标题重复。

固定GitHub项目为DPO作者参考实现eric-mitchell/direct-preference-optimization、CarperAI/trlx、huggingface/trl，截止2026-09-04。当前只准备README/许可缓存，尚未核读，不执行上游脚本。缓存/private/tmp/aiwiki-alignment-013e可从仓库清单恢复。
