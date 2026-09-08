# 元指导文件索引

这是本项目可版本化的工作方法，不是另一套百科正文。入口为 [AGENTS.md](../../AGENTS.md)。规范版本与必需文件登记在 [manifest.json](manifest.json)；所有规范随 Git 历史审查，不依赖聊天记录或临时脚本才能理解。

## 按任务读取

| 工作 | 先读的权威文件 |
|---|---|
| 新接手、贡献与提交 | [贡献入口](../../CONTRIBUTING.md) |
| 目标、范围、完成定义 | [项目章程](CHARTER.md)、[整版验收](../ACCEPTANCE.md) |
| 原方案逐项查漏、要求到证据的追踪 | [要求对照表](REQUIREMENTS.md) |
| 原创写作与历史/算法/工程模板 | [编辑规范](../EDITORIAL.md)、[文案规范](../STYLE.md) |
| 找资料、核事实、引用与许可 | [研究规程](RESEARCH.md) |
| 翻译、术语、讲解与练习 | [双语与教学规范](BILINGUAL.md) |
| 专业、易懂、有趣的逐篇判定 | [内容质量表](CONTENT-QUALITY.md) |
| 路由、数据、交互与性能 | [架构契约](ARCHITECTURE.md)、[确认设计](../DESIGN.md) |
| 批量出版、保全、纠错与续做 | [工作流程](WORKFLOW.md) |
| 测试选择、预览与发布证据 | [验证流程](VALIDATION.md) |
| 私有备份、恢复与数据保护 | [运行规程](OPERATIONS.md) |
| 重要决定、规范变更与迁移 | [决策记录](DECISIONS.md) |
| 当前内容和未完成工作 | [进度](../PROGRESS.md)、[生成覆盖报告](../coverage.json)、当前批次 NEXT |
| 历史检查和故障背景 | [QA 记录](../QA.md)、[工作目录恢复](../WORKSPACE-RECOVERY.md) |

## 规范层级与维护

用户明确要求优先。本仓库章程定义范围，专题规范定义方法，模板帮助执行，研究/QA/NEXT 记录描述已发生的事实；旧日志不是现行规范。上游指南不能覆盖事实、许可或技术契约。遇到冲突先保全证据，在本批记录写清采用的规则与理由；涉及目标变化时不能自行减量。

唯一数据来源：配额和主题在 `src/data/`，正文在 `src/content/articles/`，正式类型在 `src/lib/types.ts` 与 `src/content.config.ts`。不要为了补文档再造一份人工维护的当前计数或第二套生产 schema。

新增规范需登记 manifest，并从这里链接。政策变化在提交说明与受影响的批次记录解释；迁移旧格式时保留原始记录。`npm run validate:guidance` 检查必需文件、相对文件链接、命令与目标一致性；不检查外网可达性、链接锚点、知识正确性或规范执行效果。

## 可复制模板

- [主题研究与审校](templates/topic-review.md)
- [批次交接](templates/batch-handoff.md)
- [纠错记录](templates/correction.md)
- [论文导读与项目验收](templates/companions.md)
- [决策与规范变更](templates/decision.md)

这些是工作模板，不是已完成的审校记录，也不会计入正文、论文导读或项目验收。
