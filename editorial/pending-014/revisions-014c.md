# 014c 草稿期纠正

2026-09-23，单AI作者检查，未出版或冻结。

1. 两个程序入口补齐列表转数组：`implicit.solve_rows`和`fm.objective_gradient`。原型与测试原件在preflight-014c/initial-api；新增两项等价测试，47项通过。
2. 概览的裸集合`{1,5}`被MDX当作表达式。原文保存在draft-revisions-014c/literal-set。第一次转行内代码的替换范围过宽，改到了程序内集合；实际MDX执行报SyntaxError，输入及相关报告完整存overbroad-set-escape。恢复代码块为已测原型，保留正文行内集合；后续71项及literal十二篇通过。报告未仅刷新哈希。
3. 实看图示后，将矩阵分解中文“二阶潜因子”改为“二维潜因子”，避免与FM的二阶交互混淆。改变该题中文正文/描述、配置与生成器，以及相应图文标签；公式、代码、数值和英文未变。原稿、脚本、设置、第一版检查点及报告在draft-revisions-014c/latent-dimension，原图在figure-revisions-014c/latent-dimension。第一版浏览器截图与36项报告仍在/private/tmp/aiwiki-014c-figures，稍后复制入仓库。旧检查点仅证明修订前输入，当前根目录reviewed报告已重跑并绑定当前字节。

逐节双语检查覆盖全部12稿；32公式对/24问答对对应。既有十一图测试、71正文检查及schema/prose/MDX/literal均重跑通过；浏览器实看须使用当前修订图，不能沿用旧中文图的视觉结论。所有出版数量仍为661/1322。
