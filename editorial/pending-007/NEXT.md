# 第7批续做

当前300主题/600正文，已完成前6批写作及记录范围内的检查。第7批50题清单见[007.json](../../docs/batches/007.json)。建议首组一次完成8题：adagrad、rmsprop、adam、adamw、learning-rate-schedules、warmup、cosine-annealing、cyclical-learning-rates；合并构建，不减少逐题来源/数值/双语检查。

先读已有来源ID和对应正文，避免重复SGD、动量、epoch/step、权重衰减：自适应累积平方梯度、EMA偏差修正、epsilon放置、Adam与解耦衰减、调度计时单位、warmup连续性/起点、余弦边界/重启、三角循环长度。不同方法要有独立实际程序与可手算参照，不能只换参数复述同一文案。

可复用固定来源pytorch-sgd-2-8与已有adamw-2019，但新题的具体原始来源尚未核读；先查询sources.ts，保持旧source对象不变。RMSProp应核对Hinton课程讲义归属，避免虚构原论文；Adam核对固定版本与已知理论局限，不写通用收敛保证。

出版流程保留/tmp/aiwiki_author_next.py、/tmp/aiwiki_six_sources.py、prepare_final_six.py、stage_final_six.py、preserve_final_six.py供下一轮适配。恢复工作树仍为/tmp/ai-wiki-recovery-20260906，必须显式workdir。pending-006的原稿不删除、不覆盖。下轮将新草稿保存到pending-007，而不是照抄辅助脚本中的006目录。

300里程碑的具体本地验证和云端headSha状态见docs/QA.md；完整门禁仍应complete=false。新轮先实查git状态及最新CI，再动手。
