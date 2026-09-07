# 第7批50/50；下一步第8批

全站350主题/700正文、653来源、82事件。第7批五十主题全部完成注明范围的写作与AI技术检查，未冒充独立人工审校。下一组按docs/batches/008.json起始：VICReg、DINO、masked autoencoders、predictive coding、metric learning、triplet loss、siamese networks、disentanglement。新主题未写，不能提前计数。VICReg来源已作为Barlow对照初步核读第4页，完整主题仍需补充研究与实现。

第7批末组/tmp/aiwiki_007f_common.py、write_007f_*.py、prepare_007f.py、stage_007f.py、preserve_007f.py、record_007f.py供适配，不可重跑已冻结/集成步骤。新文章审校日期和新来源访问日为2026-09-07，旧来源对象不改。plot-self-supervised-objectives.py与实际样本数据已入仓。

固定讲义ng-sparse-autoencoder-notes第16页实际图像核验，KL增补项印在sigmoid导数之外；按第15页目标重新推导时必须乘h(1-h)，正文和17参数独立有限差分明确说明。MoCo采用论文算法1的先query更新、后key EMA、再旧key入队顺序。SimCLR模型增加真实非线性投影tanh。停止梯度测试必须固定目标值，不能错用全部目标重算的全导数。

冻结元数据沿用的通用清单在正式reviews中按本批实际检查范围收窄，旧文件保留；下一轮直接从实际测试总结编写清单，避免继续复制不适用的检查项。显式工作树/tmp/ai-wiki-recovery-20260906；原Desktop访问问题不重试不覆盖。先核实git和当前提交CI headSha结果，见docs/QA.md。Git空白检查排除生成SVG，更新数字时不要改变固定目标300事件。

以下保留此前记录：

# 当前续做：第7批40/50

全站340主题/680正文、641来源、82事件。消息传递、等变网络、神经ODE、胶囊网络、神经能量、表示学习、分布式表示、自编码器八题已出版。下一组按docs/batches/007.json索引40起：去噪/稀疏/收缩自编码器、对比学习、InfoNCE、SimCLR、MoCo、BYOL、SimSiam、Barlow Twins。尚未核读写作，不提前计数。

本轮/tmp/aiwiki_007e_common.py、write_007e_*.py、prepare_007e.py、stage_007e.py、preserve_007e.py、record_007e.py供适配，不可重跑已冻结/集成步骤。生成器plot-structure-representations.py及实际计算数据已保留。新消息传递篇专注可学习距离滤波与批次隔离，区别于GNN总论；AE是线性秩一训练、略高于精确PCA界，不能写成已达到精确最优。

显式工作树/tmp/ai-wiki-recovery-20260906；原Desktop旧文件访问问题不重试不覆盖。先核实git和当前提交云端headSha结果，见docs/QA.md。排除自动SVG的Git尾空格检查；更新文档时用具体计数字段，不要把固定目标300事件随当前主题数量递增。

以下保留此前记录：

# 当前续做：第7批32/50

全站332主题/664正文、627来源、82事件。高效架构、MoE、专家路由、SSM、Mamba、GNN、GCN、GAT八题已出版。原稿、程序、实际输出、测试及三组双语图的数据保留。下一组按docs/batches/007.json索引32起推进，尚未核读/写作，不提前计数。

本轮/tmp/aiwiki_007d_common.py、write_007d_*.py、prepare_007d.py、stage_007d.py、preserve_007d.py、record_007d.py供适配，不可重跑已冻结/集成步骤。图生成器plot-sequence-graphs.py。实际核读了Mamba-2和2026-03-16提交的Mamba-3；初代扫描例子仍明确自身范围，不能称最新系列完整实现。

工作树/tmp/ai-wiki-recovery-20260906；原Desktop旧文件访问问题不重试、不覆盖。先核实git及当前提交云端headSha结果，见docs/QA.md。Git空白检查排除自动SVG，避免大量生成路径尾空格输出。继续按固定Humanizer规范写具体算例，不以模板填充或目录项冒充完整文章。

以下保留此前记录：

# 当前续做：第7批24/50

全站324主题/648正文。Mixup、CutMix、SAM、损失曲面、双下降、NTK、彩票假说、NAS八题已出版。完整原稿、程序、输出、测试和三组双语图表数据保留。下一组为efficient-architectures、mixture-of-experts、expert-routing、state-space-models、mamba、graph-neural-networks、graph-convolutions、graph-attention（docs/batches/007.json索引24起）。尚未核读/写作，不提前计入完成。

本轮/tmp/aiwiki_007c_common.py、write_007c_*.py、prepare_007c.py、stage_007c.py、preserve_007c.py、record_007c.py供适配，不可直接重跑已集成/冻结步骤。图表生成器为plot-regularization-search.py。每题明确一手来源范围与CPU教学模型，不用结构绿灯冒充研究复现或独立人工审校。

显式工作树/tmp/ai-wiki-recovery-20260906；原Desktop旧文件访问问题不重试、不覆盖。下一轮先实查git及当前提交的云端headSha结果，详见docs/QA.md。Git空白检查对自动生成SVG需单独排除路径中的常规尾部空格，避免输出海量生成路径；不要为格式空白反复重画和重建。

以下保留此前续做记录：

# 当前续做：第7批16/50

全站316主题/632正文。第二组八题已出版，原稿、程序、输出、测试与三组图表生成器保留。下一组候选为mixup、cutmix、sam-optimization、loss-landscapes、double-descent、neural-tangent-kernel、lottery-ticket、neural-architecture-search（docs/batches/007.json索引16起）。这些题尚未核读和写作；先查正式目录与既有来源，不能重复计数。

本组辅助脚本/tmp/aiwiki_007b_common.py、write_007b_*.py、prepare_007b.py、stage_007b.py、preserve_007b.py、record_007b.py供适配。不要原样重跑已集成或已冻结步骤。图表生成器保存在本目录plot-training-workflows.py。显式工作树/tmp/ai-wiki-recovery-20260906；原Desktop目录旧文件访问问题不重试、不覆盖。

下一轮先核对git、当前提交云端headSha和docs/QA.md。全版未完成；不能把32项自动检查写成独立人工审校，也不能把CPU玩具例子当GPU/框架性能复现。已有知识图谱关系、正文和引用须保全。

以下保留此前续做记录：

# 当前续做：第7批8/50

全站308主题/616正文。首八题已出版，原稿、程序、输出、测试和图表生成器保留。下一组合并8题：hyperparameter-search、bayesian-optimization、population-based-training、mixed-precision、gradient-accumulation、activation-checkpointing、curriculum-learning、label-smoothing。

新题需区分搜索预算/验证选择偏差、代理模型与采集函数、真实训练状态继承、数值精度与损失缩放、样本加权累积、重算与随机状态、数据顺序假设、标签平滑目标及校准。准备独立可运行的小实例，先核读一手来源，不能仅重复前面调度/半精度定义。尚未核读下一组来源，不提前计入完成。

当前出版辅助脚本/tmp/aiwiki_prepare_007.py、stage_007.py、preserve_007.py、record_007.py供适配；不可原样重跑已集成步骤。显式工作树/tmp/ai-wiki-recovery-20260906，保留现有稿件。先检查git与本次云端headSha状态，详见docs/QA.md。

以下保留首组准备记录：

# 第7批续做

当前300主题/600正文，已完成前6批写作及记录范围内的检查。第7批50题清单见[007.json](../../docs/batches/007.json)。建议首组一次完成8题：adagrad、rmsprop、adam、adamw、learning-rate-schedules、warmup、cosine-annealing、cyclical-learning-rates；合并构建，不减少逐题来源/数值/双语检查。

先读已有来源ID和对应正文，避免重复SGD、动量、epoch/step、权重衰减：自适应累积平方梯度、EMA偏差修正、epsilon放置、Adam与解耦衰减、调度计时单位、warmup连续性/起点、余弦边界/重启、三角循环长度。不同方法要有独立实际程序与可手算参照，不能只换参数复述同一文案。

可复用固定来源pytorch-sgd-2-8与已有adamw-2019，但新题的具体原始来源尚未核读；先查询sources.ts，保持旧source对象不变。RMSProp应核对Hinton课程讲义归属，避免虚构原论文；Adam核对固定版本与已知理论局限，不写通用收敛保证。

出版流程保留/tmp/aiwiki_author_next.py、/tmp/aiwiki_six_sources.py、prepare_final_six.py、stage_final_six.py、preserve_final_six.py供下一轮适配。恢复工作树仍为/tmp/ai-wiki-recovery-20260906，必须显式workdir。pending-006的原稿不删除、不覆盖。下轮将新草稿保存到pending-007，而不是照抄辅助脚本中的006目录。

300里程碑的具体本地验证和云端headSha状态见docs/QA.md；完整门禁仍应complete=false。新轮先实查git状态及最新CI，再动手。
