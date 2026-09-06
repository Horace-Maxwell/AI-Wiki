# 第5批待出版材料

性能分析、并行计算与GPU计算已有完整双语草稿、实际输出及标准库测试，仍为written，不计入已出版文章。严格MDX/KaTeX及实际HTML检查已通过；站点关联与完整验收尚待进行。

并行章使用真实spawn进程，需把完整程序保存为.py文件运行。候选`check-article-code-file-runner.py`准备替换`scripts/check-article-code.py`的`python -c`执行方式；正式替换后须重跑全部正文程序验证，不能直接把此处候选脚本当作仓库入口。

来源、实际运行范围和草稿SHA在各主题目录内，原始工作目录为/tmp/aiwiki-next-主题ID。

GPU章的模块、可移植测试和真实设备检查脚本已保存；实际Chrome/Apple Metal非软件回退适配器通过六种形状、125输出及异步输入快照检查。GPU检查需从项目根目录运行`node editorial/pending-005/gpu-computing/test-gpu.mjs`，并保持4323预览或设置AI_WIKI_PREVIEW_URL；不把无GPU环境或CPU参照当作硬件验收。

2026-09-06更新：本目录保存出版前快照，不作为正式文章来源或额外主题计数。上述三篇与Notebook、矩阵微积分、张量、张量积、极限连续性现已迁入src/content/articles，两语最终SHA及实际检查方法见src/data/reviews.json。文件形式的Python正文执行器已在0b9b188提交启用，并通过当时204个示例回归。原始候选材料保留供追溯。Notebook真实内核记录及单独环境快照见相应目录。

积分、拉格朗日乘子、KKT、对偶性、牛顿法、坐标下降、近端方法与约束优化也已迁入正式正文；此处保留出版前快照。其真实计数与最终检查范围由内容集合和reviews.json给出，不因同时保存快照重复计数。

有限差分、傅里叶变换、微分方程、Monte Carlo积分、集中不等式、可信区间、p值与统计功效也已正式出版；这里仍保留written阶段快照，最终文章和SHA以src/content/articles及reviews.json为准。可信区间数值来自未舍入有理括区；集中不等式正式版另补明正阈值条件，快照不追改。

多重比较、置换检验、抽样偏差与互信息已迁入正式正文。本目录保留完整出版前材料，最终两语SHA与检查范围见reviews.json，不重复计数。

最大熵、贝叶斯网络、马尔可夫随机场和因子图已迁入正式正文；保留这里的written快照不重复计数。最终出版导航和英文间距编辑以正式MDX与reviews.json为准。
