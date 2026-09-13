# 011n：音乐信息检索与音乐生成的限定研究及原型

2026-09-13，事实截点2026-09-04。本组只有限定研究、两个原创程序及32项检查，没有双语稿、图、正式候选或冻结；不增加546主题/1092正文，也不算200篇论文导读。以下为单AI作者真实读取范围，不是独立人工审查。

## 主题—来源—读取位置—使用边界

| 主题 | 原始来源/实际范围 | 拟采用知识与未读范围 |
|---|---|---|
| music-information-retrieval | [FMP Chroma](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C3/C3S1_SpecLogFreq-Chromagram.html)，STFT/pitch、log pooling定义及Chroma部分；网页提取文字，相关公式已读，未看/听例子媒体 | 12平均律A4=440、半音频带、功率跨八度汇总、谐波污染与有限分辨率；不复用教程图片/录音或声明实际乐曲成绩 |
| 同上 | [FMP DTW](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C3/C3S2_DTWbasic.html)，Basic Idea至DP定义（提取5–50行）；[Subsequence](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C7/C7S2_SubsequenceDTW.html)，提取5–44行及固定源码对应递推/回溯 | 路径边界/单调/三种步，总成本和子序列自由首尾；没通读全部变体/乐曲匹配例子，不说匹配路径等于真实边界 |
| 同上 | [Spectral Novelty](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C6/C6S1_NoveltySpectral.html)，开头、log压缩、差分/半波整流/汇总及局部均值段；固定novelty代码119–138 | 明确前差分与本例当前帧后差分索引不同，gamma/窗/归一化设置不同；不称完整拍点检测 |
| 同上 | [Autocorrelation Tempogram](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C6/C6S2_TempogramAutocorrelation.html)，网页Autocorrelation、Short-Time Autocorrelation、Implementation开头与Interpretation段；未听音频/看嵌图 | 周期滞后、重叠归一化、节拍层级歧义。本例全局合成脉冲，不复现原乐曲局部tempo；不能把任何有限信号的相关峰都保证延续到整数倍 |
| 同上 | [Retrieval Evaluation](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C7/C7S3_Evaluation.html)，precision/recall定义、AP/MAP段及固定实现216–254 | 排名与相关性协议、AP按相关位置平均；无相关项本例None。网页交换第8/9位后的示例先将4/9近似成.44得.7975，精确值约.798611；不照抄过早舍入值 |
| music-generation | Huang、Vaswani、Uszkoreit、Shazeer、Simon、Hawthorne、Dai、Hoffman、Dinculescu、Eck，[Music Transformer v3](https://arxiv.org/pdf/1809.04281v3)，§3.1–3.4（layout141–237）及Table1/skew局部238–265；实际看PDF3/4页 | 符号网格与事件词表、相对注意力、因果掩码和相对张量的内存优化。128on/128off/100shift/32velocity；token相对位置不自动等于真实时间。未读全部实验/附录或试听，不采用质量/6倍速度结果 |
| 同上 | Copet、Kreuk、Gat、Remez、Kant、Synnaeve、Adi、Défossez，[MusicGen v3](https://arxiv.org/pdf/2306.05284v3)，§2.1–2.4及§3.1局部（layout125–302）；实际看PDF3/4页 | RVQ流、精确平铺与并行的条件独立假设、延迟模式、文本/色度条件及模型组成。32kHz/stride640/50Hz/4×2048是该模型设置，不同于已出版EnCodec24k例子。未复现实验/听感/训练数据许可，没有运行权重 |

PDF原URL/字节SHA见[source-downloads](source-downloads-011n.json)；网页见[主要下载](page-downloads-011n.json)和[自相关页](page-downloads-011n-autocorrelation.json)。缓存/private/tmp/aiwiki-music-011n。实际看了四张论文页，其余不称视觉核读。原文/上游媒体只在研究缓存，不随仓库再分发；repo保留精确版本/URL/SHA、读取位置与原创推导。

## 版本、失败与解释边界

arXiv版本表实读：Music Transformer首投2018-09-12，v3为2018-12-12，PDF题名Music Transformer: Generating Music with Long-Term Structure；MusicGen首投2023-06-08，v3为2024-01-30，版本页列NeurIPS2023。不要把v3日期当方法最初出现日期。

FMP的Tempo and Beat页面超过缓存器8MB上限，web工具也报content length过大，失败保留[原记录](page-downloads-011n-tempo.json)。没有放宽全局工具边界，改读同作者自相关页。FMP目录/章节列表只是定位线索；目录的当前版本号不能证明每个HTML在事实截点前均未改动。本篇只采用稳定算法和固定代码对应部分，访问日与事实截点分开。

MusicGen式6须受Ω有效时间范围约束；固定DelayedPatternProvider产生收尾位置，scatter再掩掉超出timesteps的位置。论文/说明页每秒50步、30秒1500步不能无条件套到完整有限长度表：本例无BOS的T帧/K层布局为T+K−1行。代码证明与长序列稳态简写区分，不称原论文整个推理步数错误。

Music Transformer改善的是不再展开L×L×d相对向量张量；Table1仍有L² logits项。不能把该改进写成整个注意力线性时间/空间。本例直接小张量实现，未复现skew优化。

## GitHub固定版本与实际读取

取得身份与SHA见[仓库](github-sources-011n.json)、[七份文件](github-files-011n.json)。未安装上游依赖或执行代码；原创实现不复制教程/仓库代码。

- **groupmm/libfmp**：ed057ba7f884e0fb267809707b2657ca034359a6，2026-05-26；原meinardmueller/libfmp重定向到groupmm，SHA已一致核对。MIT LICENSE全文读取，README1–45行（用途/引用/同步贡献范围）；未据此联系维护者。c3s1_audio_feature.py13–95的频率/半音边界/功率和mod12汇总；c7s2_audio_matching.py231–291递推/回溯（同分对角优先）；c6s1_onset_detection.py119–138实际谱差分/补0/局部均值；c7s3_version_id.py216–254排序/PR/AP。未读整个libfmp。
- **facebookresearch/audiocraft**：896ec7c47f5e5d1e5aa1e4b260c4405328bf009d，2025-03-13；代码MIT许可全文读。README只核相关模型入口与75–76行许可说明，LICENSE_weights只读开头24行，项目声明权重CC-BY-NC4.0，不冒称全文法律审查或可任意商用。docs/MUSICGEN.md1–36（架构/数据自述/安装需求开头）已读，其他未读，内部数据“licensed”是作者自述不独立核查。codebooks_patterns.py330–357延迟构造、134–156有效mask已读，另400–458展开模式只作定位不采用其例子；无实际Torch执行。
- **magenta/magenta**：c15687ebd1c1cc12658cd468c737d3c24c02b918，2026-01-06；README只有开头归档/inactive说明核到，其余README与LICENSE仅缓存；不据此作许可复用或代码事实主张。Music Transformer依据原论文，不把归档仓库当最新软件推荐。

FMP目录原作者说明：教程文字/图为CC-BY-NC-SA4.0，libfmp包MIT，音频按各自原许可。此处只核说明，没有复制教程素材；代码、文字、图和音频不能统一套用MIT。

## 原型和验证

[DERIVATIONS](preflight-011n/DERIVATIONS.md)完整描述MIR和generation。每题16项共32检查首次通过；原始JSON已保留，checkpoint再复算按浮点容差比较，未产生正式内容计数。

MIR从合成正弦实际STFT/色度，移调/拉伸查询找到循环10、首尾3..8、每查询帧成本约7.37e−8；独立递归枚举对照DP。八度理想折叠与实际DFT微差、自由DTW时长坍缩、空参考AP、120/60BPM同归一化自相关都测到。不能把3..8改成手填完整2..9以“匹配标签”。

generation为143参数单头条件音符模型，全部参数差分通过；300步同模式NLL2.15708→.971923，严格shift、condition差异、seed采样和固定音符时长检查通过。独立延迟表往返/缺位/收尾，以及同组并行造成.5不可能概率质量的反例验证。没有合成或试听自然音乐音频；事件列表不冒充MIDI文件，最小模型不冒充MusicGen。

下一步两题四篇完整双语正文与至少8对解释习题，然后由实际MDX计算图、候选测试、冻结和页面验收。现有011m已出版脚本禁止重跑。当前仍546主题/1092正文，音频23/25、批次46/50，论文导读0。

## 原型整数边界补查

初始32项通过后追加uint64音高和int64最小参数条件，产生两失败并保留。修正无符号减法及abs溢出，默认结果复算一致；采用checkpoint-011n-prototypes-reviewed.json及tests-checkpoint-reviewed.txt绑定最终输入，旧checkpoint保留历史用途。详见preflight-011n/revisions/integer-bounds/REASON.md。
