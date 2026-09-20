# 012g：下一组六题范围与研究入口（未写作、未核全文）

2026-09-20。下一组六题来自docs/batches/012.json。以下是原始来源发现和原创教学模型设计，不是事实审校、正文、论文导读或出版计数。2026-09-20通过搜索定位了前七个arXiv/会议入口；搜索摘要只能定位资料。正式引用前需锁版本、读方法、核公式、核作者/固定代码及许可。

| 主题 | 独立问题 | 优先原始入口 | 原创计算设计与必要反例 |
|---|---|---|---|
| video-generation | 单帧质量之外如何保留运动和时间依赖 | [Video Diffusion Models](https://arxiv.org/abs/2204.03458)；第二来源待核定 | 小型离散移动像素序列，精确条件转移与逐帧独立对照；一帧分布相同不代表速度/方向连贯。区别教学链与训练的视频扩散网络。 |
| multimodal-alignment | 共享语义坐标怎样建立，何时仍有未识别自由度 | [ImageBind](https://arxiv.org/abs/2305.05665)；CLIP已读来源仅在支持范围内复用 | 共享锚点的线性/正交对齐，秩不足方向的歧义；区分图像中心配对下作者经验结果和普遍跨模态传递保证。 |
| generative-evaluation | 质量、覆盖、分布与用途分别测什么 | [Precision and Recall](https://arxiv.org/abs/1806.00035)；[NeurIPS原文](https://papers.neurips.cc/paper/7769-assessing-generative-models-via-precision-and-recall.pdf)是同一来源，不重复计两项；另核FID原论文 | 有限概率支持的质量/覆盖，均值协方差相同但分布不同的反例；不将玩具矩距离称为真实Inception特征FID。 |
| synthetic-data-generation | 合成样本能补什么，偏差和泄漏怎样进入下游 | [CTGAN](https://arxiv.org/abs/1907.00503)、[Self-Instruct](https://arxiv.org/abs/2212.10560)、[Self-Instruct ACL版](https://aclanthology.org/2023.acl-long.754.pdf) | 小表格条件生成及下游真实留出集评估，保持独立随机种子/训练划分；保留条件关系丢失与复制训练行反例。无需执行上游模型。 |
| generative-memorization | 高似然、记忆、抽取与隐私风险有何区别 | [The Secret Sharer](https://arxiv.org/abs/1802.08232)、[USENIX正式版](https://www.usenix.org/system/files/sec19-carlini.pdf)、[Diffusion training-data extraction](https://arxiv.org/abs/2301.13188) | 完全虚构canary与可穷举候选空间，计算排名/exposure及重复率；不使用真实私人数据、不把有限玩具得分解释为一般隐私保证。 |
| multihead-attention | 多个注意力分布为何不等于一个更宽的头 | 优先复用Attention Is All You Need既有来源，需核对读取范围及固定实现 | 两头分别选择不同位置，拼接和输出投影；逐参数梯度、头置换对称性、维度/复杂度、单头受限反例。和既有attention/self-attention文章分工明确。 |

先锁定共用来源再写六组完整双语内容，复用当前通用草稿与图校验。不要每题复制新的检查框架；不要为了计数跳过实质推导、双语或必要原文阅读。无模型榜单、产品最新状态或超出2026-09-04截点的事实计划。
