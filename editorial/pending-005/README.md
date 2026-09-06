# 第5批待出版材料

性能分析、并行计算与GPU计算已有完整双语草稿、实际输出及标准库测试，仍为written，不计入已出版文章。严格MDX/KaTeX及实际HTML检查已通过；站点关联与完整验收尚待进行。

并行章使用真实spawn进程，需把完整程序保存为.py文件运行。候选`check-article-code-file-runner.py`准备替换`scripts/check-article-code.py`的`python -c`执行方式；正式替换后须重跑全部正文程序验证，不能直接把此处候选脚本当作仓库入口。

来源、实际运行范围和草稿SHA在各主题目录内，原始工作目录为/tmp/aiwiki-next-主题ID。

GPU章的模块、可移植测试和真实设备检查脚本已保存；实际Chrome/Apple Metal非软件回退适配器通过六种形状、125输出及异步输入快照检查。GPU检查需从项目根目录运行`node editorial/pending-005/gpu-computing/test-gpu.mjs`，并保持4323预览或设置AI_WIKI_PREVIEW_URL；不把无GPU环境或CPU参照当作硬件验收。
