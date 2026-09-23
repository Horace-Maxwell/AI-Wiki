# 014d 五题图文联合检查

2026-09-23，单AI作者，非独立人工审校。十完整双语稿、31公式对、20解释问答对、五实际程序与20计算SVG。61正文检查+10图数值/几何=71联合检查通过，schema/prose/MDX/KaTeX/literal十稿及别名五份通过；见checkpoint-014d-integrated.json。

所有图由两语言相同的实际MDX程序demo生成；30组合覆盖两语言×390/768/1536，检查图片响应式资源、字体回退边界、页面溢出、HTTP、控制台和框架遮罩。五题各看中文390、英文1536，共10张实际查看，未见文字裁切或数值/单位混淆。图展示双塔训练与独立采样期望、序列阶数、训练NDCG与平移、四组冷启动及MMR取舍；明确训练/合成范围，没有上游基准声称。

Browser plugin not available，使用仓库Playwright和已有Chrome，复用4323，不开新用户标签。截图及报告在figure-evidence-014d。此处只是独立图，不替代最终正文页面与搜索验收。

首次合图脚本期待不存在的figure-tests-014d-reviewed.txt；实际未变图的通过日志是initial.txt。脚本在任何正文改动前停止，留下空checkpoint和已复制截图；紧随其后的61项报告只证明当时未插图草稿。原脚本、空文件、截图和该报告保存在figure-revisions-014d/integration-input-name。修正证据文件名后才插入十个可逆图块，再重跑全部适用检查；figure-insertion-014d.json/patch证明移除图块可恢复已测原稿。

隔离正式候选的七条命令及81项正式测试通过后才合入，冻结30payload、51候选文件。图文、代码、数学没有冻结后变更。原型首次cold demo的NumPy整数序列化失败另保留initial-cold原件/日志，输出改内建整数后加回归。来源文本与实际七张原页图范围见source-evidence-014d.md，来源缓存不冒称全文。

生产回归、最终构建、页面/搜索、旧内容保全与私有备份另见最终publication记录；本联合检查不证明完整版完成。
