# 015a研究与原型已核验，接着写八篇双语正文

2026-09-23；生产仍为700题/1400正文，本次新增出版0。四题double-dqn、dueling-dqn、prioritized-replay、distributional-rl已有六项原论文限范围核读、Dopamine固定提交参考、四个原创可执行程序、42项通过测试及双语主题契约。证据见[source-evidence-015a.md](source-evidence-015a.md)、[prototype-review-015a.md](prototype-review-015a.md)及[checkpoint-015a-preflight.json](checkpoint-015a-preflight.json)。不把准备工作计为新文章。

- 所有修正前程序/测试/失败输出保留在prototype-revisions-015a；最终日志preflight-015a/tests-final.txt。两次边界修正后的教学stdout与初始示例相同；正式正文必须用当前程序，不能重跑旧构建器覆盖。
- Double DQN与DQN在本教学环境的八种子平均回报同为0.4645，四个种子失败；不能宣称实验已证实性能提升。Dueling是固定监督目标拟合；PER是有限缓存梯度算术；分类分布只做五原子投影/目标拟合，均不冒充完整基准复现。
- 下一步按settings-015a.json写四题八篇完整正文、25公式对及每题四解释习题，使用现有preflight程序/输出和已核论文范围。保留分布中文别名以便搜索；正文用“回报分布强化学习”区分分布式计算。
- 完整MDX、计算图、正式候选、冻结出版、最终构建/链接/E2E及实际截图仍未做；不要据此增加覆盖计数。源PDF与上游代码只在临时缓存，永久研究清单存research-inputs-015a，不分发原文。
- 工作基线40cbec15be580db631034251963d087fcea7f05c；旧文件只能保全，本交接prepend。最新实测周额度剩余57%，另一窗口未知；任一已知窗口到20%保存并暂停。全部目标未达成，goal继续active。

---

# 第15批：先写四种DQN扩展

第14批50/50完成了记录范围内的写作与验收，全站700题/1400正文；整版仍未完成。前批证据见[014j验收](../../docs/research/014-dqn-publication.md)与[交接](../pending-014/NEXT.md)。

本批正式50题来自docs/batches/015.json。先按[intake-015a.md](intake-015a.md)研究double-dqn、dueling-dqn、prioritized-replay、distributional-rl四题；现只有问题规划，尚无新来源核读、程序或正文，不计完成。原论文/版本与开源固定提交核实后，沿研究→程序→完整中英→计算图→隔离候选→冻结出版→最终验收推进。

不得覆盖前14批冻结稿、源对象或纠错记录；新程序可参考014j原创教学环境，但独立保存。本批仍需完整双语和逐题四解释习题，失败种子不能删掉。200实质论文导读及配套深化也仍未完成。默认单代理，优先复用缓存和健康4323预览；任一已知额度窗口剩余≤20%保存并暂停，最近周余60%，另一窗口未知。
