# 015e 图文集成自查

2026-09-23，单AI作者。六篇正文可逆插入三组原创计算图、12SVG。原文保存在draft-revisions-015e/before-figures，六插入块与patch可逆验证；原论点、公式、代码和元数据未改。当前正文程序报告manuscripts-015e-integrated，契约报告contracts-015e-integrated；此前initial报告只对应插图前文件。

MCTS图区分下一次模拟与最终最多访问推荐，独立UCT算例和实际288搜索场景分开。初版根表混合访问数与负均值，却用了非负色标；浏览器18场景虽通过，数值测试明确失败。原renderer、tests、15资产、首次截图与日志完整保留在figure-revisions-015e/signed-root-values。修订把次数条形图与[-1,1]均值表分开，九数值/几何检查通过，负均值、错误推荐及非单调种子均保留。

AlphaZero图把30/10计数、温度目标及负CE梯度连接，再展示全部八种子训练前后的12状态错误数和预算。独立零权重算例不是训练后的参数。MuZero图用种子1的真实/模型四序列回报，保留错误排序、根1/15访问以及八种子真实回报；264动作/3200模拟/1056更新不混成一个成本。全部数值表显示三位有效数字，图注已明确。

从实际MDX提取程序；绘图复用checkpoint-015e-drafts绑定的已执行全种子，不声称绘图重训。集成后26实际MDX数学/边界/训练测试和六篇程序执行通过，schema/prose/MDX-KaTeX/literal-AST/aliases通过，九图形测试再次通过。35项范围与后续正式检查重叠，不能相加凑数。

已直接看修订后的每题zh-390、en-390、en-1536共九张精确PNG；实际选定图未见文字重叠、裁切，负均值色标及实验失败可辨。其余九响应式场景由浏览器几何检查覆盖，不冒称全部截图逐张看过。figure-evidence-015e/observations.json绑定实际PNG。Browser plugin not available，沿用仓库Playwright与安装Chrome，现有4323图容器检查不是完整文章页面验收。

正式候选、冻结/登记、最终全站构建与页面验收尚待进行，生产计数仍716题/1432正文，新增出版0。来源和双语实质审校沿manuscript-review-015e及source-evidence-015e-partial，不新增未核论文主张。
