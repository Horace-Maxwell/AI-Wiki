# 011j发现线索：说话人识别、说话人分离、VAD

2026-09-13。仅网络搜索结果定位，未下载或核读下列全文、未锁定提交/许可、未执行模型。搜索摘要及当前默认分支不能充当事实或版本验收。下一步按共同的“何时有人说话、谁在说话、是否同一人”问题研究三题，正式计数535/1070不变。

| 方向 | 一手资料线索 | 待核范围 |
|---|---|---|
| 说话人识别/验证 | [Snyder等2017 DNN embeddings](https://www.isca-archive.org/interspeech_2017/snyder17_interspeech.html) | 注册/测试、分类训练与验证评分分工、统计池化、协议与指标 |
| 说话人表示 | [ECAPA-TDNN原论文](https://www.isca-archive.org/interspeech_2020/desplanques20_interspeech.pdf) | TDNN、通道注意力、聚合及训练损失；不直接采用榜单数字 |
| 分离/diarization | [ECAPA embeddings for diarization](https://www.isca-archive.org/interspeech_2021/dawalatabad21_interspeech.html) | 分段/聚类、说话人数、重叠及评价条件 |
| 分离工具 | [pyannote.audio项目](https://github.com/pyannote/pyannote-audio)、[原论文线索](https://arxiv.org/abs/1911.01255) | 固定事实截点前提交，先读许可证与README，再定点核DER/时间段/映射/重叠实现 |
| VAD神经方法 | [Silero VAD](https://github.com/snakers4/silero-vad/) | 版本与许可、概率阈值、迟滞/持续时间/padding、流式状态；不可把供给概率处理冒充神经推理 |
| VAD传统方法 | [WebRTC vad_core.c](https://webrtc.googlesource.com/src/%2B/refs/heads/master/common_audio/vad/vad_core.c) | 先锁定commit及许可，再核统计模型/频带/自适应/状态；不是简单能量阈值就等同WebRTC |

初次查Snyder2018时返回的是[Spoken Language Recognition using X-vectors](https://www.isca-archive.org/odyssey_2018/snyder18_odyssey.html)，对象为语言识别，不是同名的ICASSP2018说话人论文，不能串错作者贡献或实验。ICASSP2018原PDF仍待作者页/出版方定位。搜索结果中的Silero README片段只作发现，不采用速度、精度、平台保证或当前最新版声明。

建议原创程序分开：speaker-recognition做注册表示/余弦阈值与ROC、误接收/误拒绝；diarization做小段聚类、最佳标签映射与重叠/漏检/误报/混淆的时间积分；VAD做明示能量基线、迟滞与最短持续状态机，另用给定概率说明神经输出的后处理。具体公式、指标定义及范围必须核原文后再定稿。三题均不靠下载模型API调用充当独立实现，不预设源许可证或指标结果。
