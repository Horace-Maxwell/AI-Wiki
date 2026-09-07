# 第8批8/50：续做入口

当前358主题/716正文、664来源、83事件，347个正文Python程序已执行。八题完整原稿、程序、输出、四项测试与SHA在本目录；正式MDX导航按已发表主题更新并重新绑定SHA。所有检查为单AI作者技术核验，不是独立人工审校。

下一组按docs/batches/008.json索引8起：representation-collapse、linear-probes、embedding-evaluation、multiview-learning、clustering-self-supervision、pseudo-labeling、consistency-regularization、self-distillation。尚未写作，不提前计数。第8批还余42主题；全版还余642主题、217历史记录、200实质论文导读及深化。

可复用/tmp/aiwiki_008a_common.py、author_008a_1.py至8.py、prepare_008a.py、stage_008a.py、preserve_008a.py、record_008a.py。不能重跑已冻结/集成步骤。新来源与审校日期2026-09-07，既有来源对象原样保留。plot-representation-methods.py调用冻结程序生成六幅实际计算图；plot-mae-mobile.py从同一数据再生成两幅纵向手机图，正式MAE正文使用picture按600px断点选择。

本组关键边界：VICReg具体平均系数不同于照抄论文权重；DINO旧teacher raw logits更新center，teacher用新student做EMA；MAE只监督隐藏像素，展示时保留可见原像素；LMNN式训练结果0.0091不是最优，0.0025可行对照已验证；共享孪生两端均求导；Higgins定义允许因素子空间不与显示基底对齐，可逆混合仍可保持群作用解耦，跨块Jacobian指标仅测指定坐标对齐。

工作树/tmp/ai-wiki-recovery-20260906，原Desktop路径访问问题不重试不覆盖。真实预览4323，静态测试4322。下轮先核验当前git及GitHub headSha结果；原始数据保全脚本以上一提交为基准，不覆盖旧稿。Git空白检查排除自动生成SVG；计数更新不得改写300事件的固定目标。
