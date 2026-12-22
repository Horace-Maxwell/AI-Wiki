# Timeline in plain words, job 05

Read `editorial/timeline/BRIEF.md` first. Write `editorial/timeline/out/job-05.json`.

- `dncnn-first-submission` (2016-08-13 · Precision: day)
  - EN: First DnCNN preprint. First arXiv v1 submission in UTC; distinct from later journal publication, not a claim about the earliest public demonstration.
  - ZH: DnCNN论文首次提交。arXiv v1首次提交日，按UTC记录；区别于后来的期刊发表，不宣称最早公开展示。
  - Topics: image-restoration

- `tracking-identity-first-2016` (2016-09-06 · Precision: day)
  - EN: First global identity-metrics preprint. Global trajectory identity assignment underlies identification precision, recall and IDF1.
  - ZH: 全局身份指标论文首版。以整段轨迹身份分配定义身份精度、召回与IDF1。
  - Topics: object-tracking

- `pose-paf-first-preprint-2016` (2016-11-24 · Precision: day)
  - EN: First PAF preprint. The arXiv record dates the first submission to 2016-11-24; this is a manuscript date, not a conference or software release date.
  - ZH: PAF首个预印本。arXiv记录首版提交日期为2016-11-24；此条标注稿件时间，不与会议或软件发布日期混用。
  - Topics: pose-estimation

- `pointnet-first-submission` (2016-12-02 · Precision: day)
  - EN: First PointNet preprint. First arXiv v1 submission in UTC, not a conference date. Method discussion follows the inspected version.
  - ZH: PointNet 论文首次提交。arXiv v1 首次提交日，按 UTC 记录；不是会议举行日。技术讨论与核读版本对应。
  - Topics: point-clouds

- `yolo9000-v1-preprint` (2016-12-25 · Precision: day)
  - EN: YOLO9000 v1 introduces YOLOv2 and joint training. The first report improves the YOLOv2 representation and proposes joint detection/classification training for YOLO9000; the names are not fully interchangeable.
  - ZH: YOLO9000首版介绍YOLOv2与联合训练。首版报告改进YOLOv2表示，并提出利用检测与分类数据联合训练YOLO9000；这两个名称不完全等价。
  - Topics: yolo

- `soft-nms-iccv-paper-2017` (2017 · Precision: year)
  - EN: The Soft-NMS paper proposes decaying overlapping candidates. The ICCV2017 paper gives linear and Gaussian score-decay rules with selection after each update. The method remains greedy; continuous decay does not imply global optimality or a differentiable full pipeline.
  - ZH: Soft-NMS论文提出对重叠候选降分。ICCV2017论文给出线性与Gaussian降分规则，每轮按更新分数重新选择；方法仍为贪心，不能从连续衰减推断全局最优或完整流程可微。
  - Topics: nonmaximum-suppression

- `mobilenet-v1-preprint-2017` (2017 · Precision: year)
  - EN: The MobileNet preprint gives lightweight convolutions and shrinking rules. The 2017 preprint separates spatial filtering from channel mixing using depthwise and pointwise convolutions, and derives width/resolution cost effects. Arithmetic count is distinct from device latency.
  - ZH: MobileNet预印本给出轻量卷积与缩小规则。2017年预印本用逐通道与逐点卷积拆开空间滤波和通道混合，推导宽度及分辨率系数对运算量的影响；运算量不等于设备延迟。
  - Topics: mobilenet

- `densenet-cvpr-paper-2017` (2017 · Precision: year)
  - EN: The DenseNet paper describes dense connections and BC blocks. The CVPR2017 paper concatenates earlier feature maps within a block and defines growth rate, bottlenecks and transition compression. Parameter efficiency depends on the configuration.
  - ZH: DenseNet论文说明密集连接与BC结构。CVPR2017论文把同一块中早先的特征图拼接为新层输入，并定义增长率、瓶颈与块间压缩；参数效率须结合具体配置理解。
  - Topics: densenet

- `tpu-performance-paper-2017` (2017 · Precision: year)
  - EN: A TPU paper compares production inference workloads. The study compares contemporary Haswell, K80 and TPU systems and examines bandwidth, utilization and tail latency. Peak versus application throughput and chip versus host boundaries remain distinct.
  - ZH: TPU论文比较生产推理负载。研究比较同代Haswell、K80与TPU，讨论带宽、利用率和尾延迟；峰值与应用吞吐、芯片与主机边界分别保留。
  - Topics: ai-hardware-history

- `alphago-zero-paper-2017` (2017 · Precision: year)
  - EN: AlphaGo Zero studies learning through self-play. The study uses a shared policy–value network without human game demonstrations or earlier fast rollouts, while retaining rules, design and search. The 100–0 opponent is an earlier AlphaGo version.
  - ZH: AlphaGo Zero研究自我对弈学习。研究使用一个策略与价值共享网络，不用人类棋谱示范或此前快速模拟，但保留规则、设计与搜索；100比0的对手为此前AlphaGo版本。
  - Topics: alphago-history

- `lightgbm-paper-2017` (2017 · Precision: year)
  - EN: LightGBM presents gradient sampling and exclusive feature bundling. The conference paper introduces GOSS and EFB to reduce the records and features processed in gradient-tree training. Estimating weighted sums, nonlinear split scores and exclusivity conditions are separate questions; reported experimental speedups are not universal promises.
  - ZH: LightGBM提出梯度采样与互斥特征合并。会议论文介绍GOSS与EFB，以减少梯度树训练中处理的记录和特征。加权总和的估计、非线性分裂评分及互斥性条件需要分别理解，不能把论文特定实验中的加速倍数当作普遍承诺。
  - Topics: lightgbm

- `beam-stopping-2017` (2017 · Precision: year)
  - EN: Beam-search stopping guarantees retain the beam-size qualification. Huang, Zhao and Ma study when sequence decoding can stop and introduce bounded length rewards. The guarantee concerns retained candidates and cannot recover pruned branches. Recorded by paper year; the first conference day is not treated as publication day.
  - ZH: 束搜索的停止保证明确保留束宽限制。Huang、Zhao与Ma研究生成序列何时可以停止，并提出有界长度奖励。保证基于已保留候选，不能恢复已被束宽剪掉的分支；这里按论文年份记录，不把会议首日当作发表日。
  - Topics: beam-search

- `transformer` (2017 · Precision: year)
  - EN: Transformer. Introduces an attention-centered encoder–decoder architecture evaluated on machine translation.
  - ZH: Transformer。提出以注意力为核心的编码器—解码器架构，并进行机器翻译实验。
  - Topics: transformer, transformer-history

- `stereo-gcnet-first-2017` (2017-03-13 · Precision: day)
  - EN: First GC-Net preprint. First arXiv submission, not a conference event date.
  - ZH: GC-Net论文首次提交。arXiv首次提交记录，不是会议举行日期。
  - Topics: stereo-vision

- `maskrcnn-first-preprint-2017` (2017-03-20 · Precision: day)
  - EN: First Mask R-CNN preprint. First submitted on 20 March 2017, connecting detection and pixel localization through an instance-mask branch and RoIAlign. The method reading uses v3 of 24 January 2018, not the first-submission date.
  - ZH: Mask R-CNN首个预印本。2017年3月20日首版提交；以逐实例掩码分支和RoIAlign连接检测与像素定位。方法核读使用2018年1月24日v3，不混称首次日期。
  - Topics: mask-rcnn, instance-segmentation

- `tracking-deep-sort-first-2017` (2017-03-21 · Precision: day)
  - EN: First Deep SORT preprint. Appearance galleries, motion gates and matching that prioritizes recently observed tracks.
  - ZH: Deep SORT首个预印本。结合外观图库、运动门控与按最近观察优先的匹配。
  - Topics: object-tracking

- `i3d-first-preprint-2017` (2017-05-22 · Precision: day)
  - EN: First I3D and Kinetics paper preprint. First submitted22May2017, inflating2D architectures and parameters into time; distinct from the CVPR version.
  - ZH: I3D与Kinetics论文首版。2017年5月22日首版提交；2D架构与参数膨胀到时间，与CVPR会议版本分开。
  - Topics: action-recognition, video-understanding

- `pointnet2-first-submission` (2017-06-07 · Precision: day)
  - EN: First PointNet++ preprint. First arXiv v1 submission in UTC, not a conference date. Method discussion follows the inspected version.
  - ZH: PointNet++ 论文首次提交。arXiv v1 首次提交日，按 UTC 记录；不是会议举行日。技术讨论与核读版本对应。
  - Topics: point-clouds

- `china-ai-plan-publication-2017` (2017-07-20 · Precision: day)
  - EN: The Chinese government publishes its new-generation AI plan online. The webpage is dated 20 July and the State Council notice 8 July. Industry figures for 2020, 2025 and 2030 are targets, not recorded expenditure or achieved outcomes.
  - ZH: 中国政府网公开新一代AI发展规划。网页日期为7月20日，国务院落款为7月8日；2020、2025与2030的产业规模是规划目标，不是已支出金额或达成数据。
  - Topics: ai-china-history, ai-funding-history

- `gem-first-preprint-2017` (2017-11-03 · Precision: day)
  - EN: First GeM retrieval preprint. First submitted3November2017 with generalized-mean pooling; later revisions and journal publication are separate records.
  - ZH: GeM检索论文首版。首版于2017年11月3日提交，包含广义均值池化；与后续修订和期刊出版分开。
  - Topics: image-retrieval

- `pose-integral-first-preprint-2017` (2017-11-22 · Precision: day)
  - EN: First Integral Regression preprint. The arXiv record dates the first submission to 2017-11-22; this is a manuscript date, not a conference or software release date.
  - ZH: Integral Regression首个预印本。arXiv记录首版提交日期为2017-11-22；此条标注稿件时间，不与会议或软件发布日期混用。
  - Topics: pose-estimation

- `json-rfc8259-2017` (2017-12 · Precision: month)
  - EN: RFC 8259 clarifies JSON interoperability. Published in December 2017, RFC 8259 specifies JSON objects, arrays and numbers and discusses interoperability issues including duplicate member names and numerical precision. This records a format revision, not the birth of JSON. AI data pipelines still need their own contracts for identity types, missingness and measurement units.
  - ZH: RFC 8259澄清JSON的互操作约定。RFC 8259于2017年12月发布，说明JSON对象、数组与数值的语法及互操作问题，包括重复成员名与数值精度差异。这是交换格式的修订记录，不是JSON的诞生日；AI数据流程仍需另行规定ID类型、缺失与测量单位。
  - Topics: data-formats

- `ava-conference-2018` (2018 · Precision: year)
  - EN: AVA atomic-action annotations. The CVPR2018 paper provides person-centered multilabel and spatiotemporally localized action annotations.
  - ZH: AVA原子动作标注。CVPR2018论文提供人物中心、多标签与时空定位的动作标注。
  - Topics: action-recognition, video-understanding

- `mobilenet-v2-cvpr-paper-2018` (2018 · Precision: year)
  - EN: The MobileNetV2 paper describes inverted residuals and linear bottlenecks. The CVPR2018 paper connects narrow endpoints by shortcuts, applies nonlinear transformations in an expanded representation and omits an activation after projection. Its information-preservation motivation has representation assumptions.
  - ZH: MobileNetV2论文说明倒残差与线性瓶颈。CVPR2018论文把捷径放在窄端点之间，在扩展表示上做非线性变换，投影末端不加激活；相关信息保留动机带有表示结构假设。
  - Topics: mobilenet

- `catboost-ordered-paper-2018` (2018 · Precision: year)
  - EN: The CatBoost paper analyzes ordered boosting and categorical features. The NeurIPS paper studies target dependence in categorical statistics and training predictions, including permutation-based ordered constructions. This event identifies the 2018 conference paper, not the toolkit’s first release; its title does not establish unbiasedness for arbitrary tasks.
  - ZH: CatBoost论文分析有序提升与类别特征处理。NeurIPS论文研究目标统计与训练预测中的标签依赖，并讨论基于排列的有序构造。此记录对应2018年会议论文，不把它当作工具首次发布日，也不把标题中的unbiased扩展成任意任务上的无偏保证。
  - Topics: catboost

- `arcface-first-preprint-2018` (2018-01-23 · Precision: day)
  - EN: First ArcFace preprint. First submitted23January2018 before the CVPR2019 paper; later journal extensions are not silently attributed to the original version.
  - ZH: ArcFace首个预印本。2018年1月23日首版提交，早于CVPR2019论文；后续期刊扩展不能混为首版内容。
  - Topics: face-recognition

- `dgcnn-first-submission` (2018-01-24 · Precision: day)
  - EN: First DGCNN preprint. First arXiv v1 submission in UTC, not a conference date. Method discussion follows the inspected version.
  - ZH: DGCNN 论文首次提交。arXiv v1 首次提交日，按 UTC 记录；不是会议举行日。技术讨论与核读版本对应。
  - Topics: point-clouds

- `umap-preprint-2018` (2018-02-09 · Precision: day)
  - EN: The UMAP preprint introduces local fuzzy graphs and low-dimensional matching. McInnes and Healy submit the first UMAP preprint, connecting local scales, fuzzy union and low-dimensional layout. The date is the initial arXiv submission; this encyclopedia’s algorithm discussion cites the 2020 revision including Melville, keeping the versions distinct.
  - ZH: UMAP预印本提出局部模糊图与低维匹配。McInnes与Healy首次提交UMAP预印本，把局部尺度、模糊并集和低维布局联系起来。日期为arXiv首版提交日；本百科算法说明引用含Melville的2020年修订版，两个版本不混作同一次发表。
  - Topics: umap

- `revisitop-first-preprint-2018` (2018-03-29 · Precision: day)
  - EN: Revisiting Oxford and Paris retrieval benchmarks. First submitted29March2018, revisiting annotations and defining three difficulty settings and ignore rules.
  - ZH: Oxford与Paris检索基准重审。首版2018年3月29日提交，重标数据并区分三种评测难度和忽略规则。
  - Topics: image-retrieval

- `yolov3-v1-preprint` (2018-04-08 · Precision: day)
  - EN: YOLOv3 v1 describes multiple scales and per-box classes. The report combines anchor decoding, independent sigmoid classes and three detection scales; it is not an anchor-free detector.
  - ZH: YOLOv3首版描述多尺度与逐框类别。报告结合anchor解码、独立sigmoid类别与三个检测尺度；不把它写成anchor-free模型。
  - Topics: yolo

- `glue-first-preprint-2018` (2018-04-20 · Precision: day)
  - EN: The first GLUE preprint proposes multi-task evaluation. Nine tasks and a diagnostic suite support cross-task comparison. Tasks use different metrics; the combined score is not a universal sentence-understanding rate.
  - ZH: GLUE首版预印本提出多任务评测。九种任务与诊断题集支持跨任务比较；不同任务使用不同指标，综合分数不是所有句子的统一理解率。
  - Topics: ai-benchmarks-history

- `depth-mono-first-2018` (2018-06-04 · Precision: day)
  - EN: First Monodepth2 preprint. First arXiv submission, not a conference date; method scope follows the inspected version.
  - ZH: Monodepth2论文首次提交。arXiv首次提交记录，不是会议举行日；技术范围以实际核读版本为准。
  - Topics: depth-estimation

- `darpa-ai-next-announced-2018` (2018-09-07 · Precision: day)
  - EN: DARPA announces AI Next. The announcement proposes more than two billion dollars across multiple years and new and existing programs. It is not recorded as that year’s spending or all US AI investment.
  - ZH: DARPA宣布AI Next计划。公告提出跨多年、新旧项目组合的超过二十亿美元投资；不把它写成当年实际支出或全美AI投资总额。
  - Topics: ai-funding-history

- `rl-textbook-second-hardcover-2018` (2018-11-13 · Precision: day)
  - EN: The second-edition Reinforcement Learning hardcover is published. The publisher dates the hardcover toNovember13 and separately lists the ebook onOctober19. This event concerns the hardcover and does not conflate an earlier working draft with the final second edition.
  - ZH: 《强化学习导论》第二版精装出版。出版方将精装日期列为11月13日，电子版另列10月19日；此事件明确指精装，不把旧工作稿与最终第二版混用。
  - Topics: sutton-barto

- `pose-video-first-preprint-2018` (2018-11-28 · Precision: day)
  - EN: First VideoPose3D preprint. The arXiv record dates the first submission to 2018-11-28; this is a manuscript date, not a conference or software release date.
  - ZH: VideoPose3D首个预印本。arXiv记录首版提交日期为2018-11-28；此条标注稿件时间，不与会议或软件发布日期混用。
  - Topics: pose-estimation

- `ec-coordinated-ai-plan-2018` (2018-12-07 · Precision: day)
  - EN: The European Commission issues its coordinated AI plan communication. COM(2018)795 records preparation involving Member States, Norway and Switzerland, with actions on investment, data, talent and trust. Budget scopes and future targets are not achieved outcomes.
  - ZH: 欧委会发布AI协调计划文件。COM(2018)795记述成员国及挪威、瑞士参与准备，组织投资、数据、人才与信任行动；预算范围和未来目标不等于已实现结果。
  - Topics: ai-europe-history, ai-funding-history

- `slowfast-conference-2019` (2019 · Precision: year)
  - EN: SlowFast conference paper. The ICCV2019 paper uses two pathways with different temporal sampling rates and channel capacities.
  - ZH: SlowFast会议论文。ICCV2019论文用不同时间采样率及通道容量的两支路建模视频。
  - Topics: action-recognition, video-understanding

- `efficientnet-icml-paper-2019` (2019 · Precision: year)
  - EN: The EfficientNet paper proposes compound scaling and a B0 baseline. The ICML2019 paper coordinates depth, width and resolution around a searched baseline. Compute approximations, integer rounding and hardware latency need separate checks.
  - ZH: EfficientNet论文提出复合缩放与B0基础网络。ICML2019论文协调深度、宽度与分辨率，在搜索得到的基础网络上构造模型族；计算近似、整数取整与硬件延迟应分别核对。
  - Topics: efficientnet

- `openai-forprofit-subsidiary-2019` (2019 · Precision: year)
  - EN: OpenAI creates a for-profit subsidiary. The organization’s structure account records a for-profit subsidiary in2019 with the stated aim of scaling research and deployment. Stated aims are separated from outcomes.
  - ZH: OpenAI建立营利子公司。组织架构页回顾2019年建立营利子公司，目的表述为扩大研究与部署；机构目标和实际结果分开。
  - Topics: openai-history

- `superglue-first-preprint-2019` (2019 · Precision: year)
  - EN: SuperGLUE proposes harder language tasks. The first version responds to shrinking GLUE headroom while recognizing remaining difficult tasks and phenomena. Approaching a particular human reference does not solve all language understanding.
  - ZH: SuperGLUE提出更难的语言任务。首版回应GLUE改进空间缩小，仍指出任务与语言现象的剩余困难；接近特定人类参照不等于解决全部语言理解。
  - Topics: ai-benchmarks-history

- `bert-naacl-publication-2019` (2019 · Precision: year)
  - EN: The BERT paper appears in NAACL proceedings. The 2019 proceedings paper describes bidirectional masked pretraining and downstream fine-tuning. Proceedings publication is distinguished from the preprint’s first submission in 2018.
  - ZH: BERT论文刊于NAACL会议录。2019会议论文说明双向掩码预训练与下游微调；会议录发表与2018年的预印本首次提交分开。
  - Topics: transformer-history, foundation-models-history, bert

- `cka-representation-comparison` (2019 · Precision: year)
  - EN: CKA research makes invariances in representation comparison explicit. Kornblith and colleagues compare representation similarities in 2019 and analyze high-dimensional limits of invertible-linear invariance. Geometric similarity on finite samples does not establish semantic or causal identity.
  - ZH: CKA研究明确表示比较应保留的不变性。Kornblith等在2019年论文中比较表示相似度，分析可逆线性不变性的高维局限。有限样本上的几何相似不等于语义或因果机制相同。
  - Topics: representation-geometry

- `locatello-disentanglement-2019` (2019 · Precision: year)
  - EN: Disentanglement research makes identifiability assumptions explicit. Locatello and colleagues analyze identifiability in unsupervised disentangled representation learning at ICML. Under the specified continuous latent-variable assumptions, observational distributions do not uniquely determine factors. The theorem’s conditions matter; it does not say that all unsupervised learning is useless.
  - ZH: 无监督解耦研究明确可识别性条件。Locatello等人在ICML论文中分析无监督解耦表示的可识别性，说明特定连续潜变量假设下观测分布无法唯一确定因素。结论需保留定理条件，不能扩展为一切无监督学习都没有用。
  - Topics: unsupervised-learning

- `pose-hrnet-first-preprint-2019` (2019-02-25 · Precision: day)
  - EN: First HRNet preprint. The arXiv record dates the first submission to 2019-02-25; this is a manuscript date, not a conference or software release date.
  - ZH: HRNet首个预印本。arXiv记录首版提交日期为2019-02-25；此条标注稿件时间，不与会议或软件发布日期混用。
  - Topics: pose-estimation

- `deep-learning-turing-announced-2019` (2019-03-27 · Precision: day)
  - EN: ACM announces the joint deep-learning Turing Award. The March27,2019announcement names Bengio,Hinton andLeCun for the2018award. Announcement and award years are separated, and the planned future ceremony is not treated as a verified occurrence.
  - ZH: ACM公布三位深度学习研究者获图灵奖。2019年3月27日公告宣布Bengio、Hinton与LeCun获得2018年奖项；公告年份与奖项年份分开，未来典礼计划不当已核实举办记录。
  - Topics: hinton, lecun, bengio

- `depth-midas-first-2019` (2019-07-02 · Precision: day)
  - EN: First MiDaS dataset mixing preprint. First arXiv submission, not a conference date; method scope follows the inspected version.
  - ZH: MiDaS数据混合论文首次提交。arXiv首次提交记录，不是会议举行日；技术范围以实际核读版本为准。
  - Topics: depth-estimation

- `gpt2-final-model-release-2019` (2019-11-05 · Precision: day)
  - EN: GPT-2 releases its largest 1.5B version. The 5 November announcement completes the largest stage of the release with code and weights. Terms and reproducibility conditions still need to be checked for each artifact.
  - ZH: GPT-2发布最大1.5B版本。11月5日公告完成分阶段发布的最大版本并提供代码与权重；不同材料的许可与可复现条件仍需分别核查。
  - Topics: open-models-history

- `dbnet-first-preprint-2019` (2019-11-20 · Precision: day)
  - EN: First DBNet preprint. First submitted20November2019, using differentiable binarization during text-detector training; distinct from its AAAI2020venue.
  - ZH: DBNet首个预印本。2019年11月20日首版提交，以可微二值化参与文字检测训练；与AAAI2020会议年份分开。
  - Topics: ocr

- `nist8280-demographic-effects-2019` (2019-12-19 · Precision: day)
  - EN: NIST demographic-effects recognition report. Published19December2019, report8280 distinguishes verification/identification errors and demographic differentials without establishing their causes.
  - ZH: NIST人脸识别人群差异报告。2019年12月19日发布8280号报告，区分验证与识别的错误及人群差异；未建立差异成因。
  - Topics: face-recognition

- `mmlu-first-preprint-2020` (2020 · Precision: year)
  - EN: MMLU evaluates language models with 57-subject multiple-choice questions. The first version reports a specified prompting and answer-probability selection procedure. Subject names do not directly establish professional practice capability.
  - ZH: MMLU用57学科选择题评测语言模型。首版报告特定提示与答案概率选择流程；不能把科目名称直接当作模型具备职业执业能力的证据。
  - Topics: ai-benchmarks-history
