# 011b 两题计算图验收

共8张原创SVG：两题各中英桌面/手机。`render-topic-model-examples.py`直接执行同一题的完整双语MDX程序，并复用本仓库已检查的Canvas和自适应文本布局；数值JSON不同则拒绝覆盖。默认读草稿，`--production`只能读正式正文。

八项数值/图形绑定检查通过，覆盖全部条形值/宽度/标签、每个轨迹点、主题词排序、手算责任、困惑度分母、移除计数反例、标签交换及精确/采样预测。`browser.json`有12组两语言/三宽度的独立picture验证和四备用字体界限检查；本目录四张PNG均实际查看。没有把独立图验收当作完整文章E2E。

四篇草稿已插图，原稿可由figure-insertion-011b.patch/json精确恢复；插图后的45项直接MDX检查与schema/公式/literal-prose AST/别名/文案扫描均通过。当前图和文稿SHA见validation.json；插图前报告保留作历史证据。下一步正式候选与文章页面验收，生产仍506题/1,012篇。
