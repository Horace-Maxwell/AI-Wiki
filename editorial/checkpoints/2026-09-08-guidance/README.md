# 元指导文件交付核验

2026-09-08 按用户“先把所有元指导文件落在 repo”的要求重新核验。现有 22 份规范均已纳入 Git，逐字节与私有远端 main `558c0545b15c53ce94948840651a1a106d42ed6c` 比对一致；本次保留原规范，补存交付证据。

入口是 [AGENTS.md](../../../AGENTS.md) 与 [规范索引](../../../docs/governance/README.md)。[要求对照表](../../../docs/governance/REQUIREMENTS.md) 将原建设方案分为 R01—R19，分别连接执行规范、产物与验收证据；[内容质量表](../../../docs/governance/CONTENT-QUALITY.md) 规定专业、易懂、有趣的逐篇判定，[文案规范](../../../docs/STYLE.md) 约束自然表达及技术内容保护。

[validation.json](validation.json) 保存 22 份文件与 manifest 的 SHA-256、实际远端 SHA、PRIVATE 可见性和本次两条检查命令的输出。`validate:guidance` 核对 154 个本地链接、命令和目标；`test:guidance` 的 4 项回归通过。既有 CI 已运行这两条检查，后续修改规范仍需执行。

这些证据证明规范已落仓并完成结构检查，不代表每篇文章已按全部规范完成实质审查，也不验证外网可达性或链接锚点。后续工作按任务读取相关规范；当前进度继续以生成覆盖报告为准，不在此复制动态数量。
