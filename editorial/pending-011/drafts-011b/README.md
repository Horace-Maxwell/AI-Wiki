当前进展：四篇已插图；45项正文检查和8项图检查通过，独立浏览器12组及实际4张图已看。当前正文报告为各题validation-integrated.json；下面保留插图前记录，不能用旧SHA证明新文件。下一步正式候选、冻结和完整页面验收，仍未计入出版。

# 011b：两题四篇完整双语草稿

- `topic-models`：七组公式、四解释练习、完整普通pLSA EM程序。23项当前正文检查见`validation-corrected.json`；原`validation.json`保留无效相关ID的失败，元数据已改为真实`cluster-evaluation`。
- `latent-dirichlet-allocation`：八组公式、四解释练习、完整collapsed Gibbs/小状态枚举程序。22项检查见该题`validation.json`。
- schema、MDX/KaTeX、literal-prose AST、别名及套话扫描均通过，各有本目录实际日志。LDA的生成模型、积分后验、移除再采样、预测平均和标签交换分开解释；所有数学、代码、例子和来源中英对应。
- 共四项去重Source对象；Blei2003为两题共享，必须按相同对象复用。`shared-blei-source.json`只是该对象的写作辅助副本，不额外计来源或主题。

目前没有本组图、冻结目录或正式页面，不增加已出版506题/1,012篇。不要重跑临时初稿生成脚本覆盖当前稿；可复用检查器在scripts/check-topic-model-drafts.py。下一步计算图、数值/浏览器检查、插图后输入检查、隔离正式路径验证，再冻结合入。
