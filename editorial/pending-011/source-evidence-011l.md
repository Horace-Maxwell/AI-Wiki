# 011l：语音合成、声码器、WaveNet与Tacotron的限定研究

2026-09-13核读；事实截点2026-09-04。四个独立主题分别解释文本到语音的任务链、声学表示到波形、样本级自回归模型、文本到声学帧的注意力模型。正文尚未写作，不增加540主题/1080篇，也不计入200篇论文导读。以下是单AI作者实际阅读范围，不是人工或独立同行评审。

## 主题—来源—借鉴点—缺口

| 主题 | 原文与实读位置 | 拟采用知识及限制 |
|---|---|---|
| text-to-speech | Black/Lenzo，[Flite2001](https://www.cs.cmu.edu/~awb/papers/ISCA01/flite.pdf)，§4语言/词典/声音组件（layout143–177）、§6.1词典与规则回退（251–263） | 前端规范化、音素、词典、语言组件和声音库存；这里language组件不是ASR统计语言模型。未核全部架构/速度实验，未复用CMUDICT数据，年份2001不编造具体会议日 |
| text-to-speech | Ren等，[FastSpeech2019](https://papers.neurips.cc/paper/8580-fastspeech-fast-robust-and-controllable-text-to-speech.pdf)，§3.2/3.3，PDF4/5页实际查看 | 时长重复、速度因子、对数时长目标、teacher注意力argmax计数、focus选头；没有复现LJSpeech成绩/270倍等速度数字。作者Yi Ren、Yangjun Ruan、Xu Tan、Tao Qin、Sheng Zhao、Zhou Zhao、Tie-Yan Liu在首页核读 |
| vocoder | John Coleman，[Oxford source-filter](https://www.phon.ox.ac.uk/jcoleman/source_filter.htm)，提取的完整正文 | 周期/湍流激励可混合、声道共振滤波、共振峰与基频不同。未听音频/查看嵌图，不采用人口分组基频数字或所有语音分类；网页未确认发布日 |
| vocoder、tacotron | Griffin/Lim，[Signal Estimation from Modified Short-Time Fourier Transform,1984](https://dub.ucsd.edu/CATbox/Reader/GriffinLimMSTFT.pdf)，§II式5/6，§III式12–14；印刷237/238页（PDF2/3）实际查看 | 用平方窗归一化的最小二乘ISTFT、替换幅度与一致性投影、零系数相位约定；非增目标不保证全局/唯一/真实相位。附录证明未通读，未复现实验；简化OLA与精确逆变换不能混同 |
| wavenet | van den Oord等，[WaveNet arXiv1609.03499v2](https://arxiv.org/pdf/1609.03499v2)，§2至§2.5（layout75–105、170–285），PDF3/4页实际查看 | 自回归分解、因果扩张卷积、µ-law256类、门控、残差/skip、全局/局部条件。未核全部实验与听感成绩；教学模型不含条件栈、不称原模型复现 |
| tacotron | Wang等，[Tacotron arXiv1703.10135v2](https://arxiv.org/pdf/1703.10135v2)，§3.1CBHG、§3.3/3.4、§4（layout173–191、235–311），PDF4/5页实际查看 | 内容注意力、每步r帧、每r帧教师反馈、后处理CBHG、线性幅度谱/Griffin-Lim、等权L1与零填充。未核完整MOS、消融或自然语音指标；不把Tacotron2代码反推原版设计 |

PDF与layout的原URL/SHA见[source-downloads](source-downloads-011l.json)与[FastSpeech补充](source-downloads-011l-fastspeech.json)。缓存/private/tmp/aiwiki-tts-vocoders-011l；上述8张论文页图实际查看，其余页面不称视觉核读。缓存不是唯一交付：下载清单、固定URL/SHA、实读位置、原创推导和程序落仓库；受版权保护的原文/图不随仓库再分发。

## 版本和具体事实

1. WaveNet [公告](https://deepmind.google/blog/wavenet-a-generative-model-for-raw-audio/)日期2016-09-08、署名Aäron van den Oord/Sander Dieleman；只读日期/署名/引言。[arXiv版本表](https://arxiv.org/abs/1609.03499)首投2016-09-12、v2为2016-09-19。这是不同事件，不合并成唯一“发表日”。公告的50%差距宣传不作本项目结果。
2. [Tacotron版本表](https://arxiv.org/abs/1703.10135)首版2017-03-29、v2为2017-04-06；v2 PDF标题“Tacotron: Towards End-to-End Speech Synthesis”。原版80维mel、r帧组、末帧回馈、后处理线性谱，再用Griffin-Lim。论文的幅度1.2次方与50次迭代是作者选择，约30次足够的观察不是通用收敛界。
3. 原Tacotron配置24kHz、50ms窗、12.5ms步、Hann、2048FFT、预加重.97、r=2；等权L1 mel/linear，包含零填充帧以帮助尾部行为。不能说该原版已经使用Tacotron2的学习式stop gate。PDF5页看见24.6h单一专业说话人背景，未据此作性能或泛化结论。
4. FastSpeech时长来自teacher注意力的逐帧argmax计数。focus是逐行最大权重的均值，反向one-hot也能得1，故不能保证顺序正确。原时长预测器是两层Conv1D/ReLU/LayerNorm/dropout加线性，使用log时长MSE；本原型是log1p线性回归，处理零时长，明确不是同一训练器。
5. FastSpeech例子D=[2,2,3,1]、α=.5得到[1,1,2,1]；这里选显式half-up而非Python银行家舍入。α更大一般更慢；离散舍入可丢音素、长度不是连续精确倍数，程序展示而不掩盖。

## 固定GitHub代码与许可

取得身份/SHA见[github-sources](github-sources-011l.json)及[github-files](github-files-011l.json)。三个README均仅缓存、未核读，不能写成通读整个项目。没有安装依赖、执行上游代码、下载模型或复制实现。

- **festvox/flite**：6c9f20dc915b17f5619340069889db0aa007fcdc，2022-05-16。COPYING第1–43行实读CMU主要条款，要求保留作者/标记修改；是多许可合集，其他例外/构建工具没有全部审查，不笼统宣称整个仓库只有BSD。lang/usenglish/us_text.c 244–279、331–365：token处理入口/上下文与电话模式/断句；未通读全部前端规则。
- **librosa/librosa**：f808bac0812469049fd8167c87f45813b7d57b32，2026-08-22。ISC许可全文核读。core/spectrum.py 2671–2688、2833–2924：Griffin-Lim签名和循环，现代默认momentum=.99、随机相位初始化、ISTFT/STFT、momentum/(1+momentum)、abs+tiny归一化。原1984无动量，与现代默认不能混写；本文循环边界也不同。core/audio.py 2124–2148、2226–2257核读µ压缩/扩展和量化，库使用digitize及有符号索引，本例0..Q−1最近网格约定不同，不声称逐样本等同PCM标准或库实现。
- **NVIDIA/tacotron2**：185cd24e046cc1304b4f8e564734d2498c6e2e6f，2020-06-11。三条款BSD全文核读。model.py 30–82为location-sensitive attention，420–449为gate阈值/最大步推理停止；loss_function.py完整约20行是mel前后MSE+gate BCE；text/numbers.py完整约72行为数字/货币/序数/年份规范化。版本比较用，不能替代Tacotron1论文。numbers.py另注明上游归因，本次没有复制代码，也不宣称核完所有传递许可。

## 研究工具修正

Oxford无HTTP charset但meta声明iso-8859-1，旧缓存器强制UTF-8失败；WaveNet页面裸alt属性产生None导致拼接失败。保留[首轮失败](page-downloads-011l.json)、[修正取得](page-downloads-011l-corrected.json)和[原工具/原因/测试](../tool-corrections/011l-html-cache/REASON.md)。新工具识别HTTP/meta/BOM默认编码、记录响应字节SHA，缓存统一UTF-8；裸alt变空串。5项回归及两个实际页面取得通过，没有把下载状态当阅读证明。

## 原创程序和检查

[推导与界限](preflight-011l/DERIVATIONS.md)对应四个实际程序，每题16项共64检查：前端歧义/时长梯度、STFT独立最小二乘/GL非增、全部49个WaveNet标量梯度/严格因果、分组反馈/注意力和声学双L1梯度。原始输出保存，checkpoint实际复跑并按明确容差核对；不保证FFT逐位复现。HTML缓存另有5项检查，不算算法64项。

首轮63/64，µ-law端点2.22e-16舍入触发严格相等；次轮62/64，FFT种子复算/符号幅度在2.92e-16内变化。旧日志/测试与修正原因保留preflight-011l/revisions。改用1e-15、1e-14或1e-13绝对容差，未改算法结果；后续移除WaveNet未接输出的第三残差增益，预测/训练/采样与旧版完全相同，重新检查最终文件。TTS输入边界的检查前修正也已保全。

下一步写八篇完整双语正文，各至少四个解释习题，再从实际MDX计算16张图。当前没有011l MDX、图、正式候选、冻结或出版登记。已有011k插图器和出版器禁止重跑。
