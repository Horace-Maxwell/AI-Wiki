# 011h：语音识别五题的限定研究与60项原型检查

2026-09-13，生产基线287c875a1bcd24bc20c86a50b85ddaa8f1fb387a。下一组speech-recognition、hmm-speech、ctc、rnnt、whisper已有研究及5个原创原型，各12项检查，共60项首次通过。未写本组MDX、未制图、未候选/冻结，正式仍528主题/1,056正文，第11批28/50。单AI作者，不是人工同行审校。

## 一手资料及实际读取范围

缓存目录/private/tmp/aiwiki-speech-recognition-011h。PDF清单source-downloads-011h.json与补充source-downloads-011h-rabiner-text.json；网页page-downloads-011h.json；公开项目github-sources-011h.json；固定文件github-files-011h.json。下载、提取或检索摘要不等于全文阅读。部分定位工具输出截断，后续只补读下列必要范围，未声称读完整篇/整个仓库。

| 来源 | 实际读到的范围 | 支持内容与限制 |
|---|---|---|
| Rabiner1989，[IEEE论文大学存档](https://www.fceia.unr.edu.ar/prodivoz/Rabiner_1989.pdf) | 物理3/印刷259页式5—6时长，物理6/262页式12—21路径/前向，物理11/267页连续发射密度及式49—54；三页均实际视觉查看。另定位左到右模型段落，未全文读取所有应用/实验 | 几何时长、路径求和与max区别、连续Gaussian/混合和重估脉络。本例用单Gaussian、显式最终退出与有界参数，不是完整GMM或论文识别系统 |
| Rabiner[另一大学扫描件](https://www.ee.columbia.edu/~sfchang/course/svia-F03/papers/rabiner-hmm-tutorial-89.pdf) | 成功取得但没有可提取文本层，未将其当作已读全文；随后换上面的同作存档，保留首次缓存和报告 | 不用空提取结果支持事实；实际阅读引用可检索副本与视觉页 |
| Graves等2006，[CTC原始论文](https://www.cs.toronto.edu/~graves/icml_2006.pdf) | 第3节路径分布/标签合并及greedy限制；实际视觉查看物理4—5页式5—13、前向/反向与终止式8。未读取/复现TIMIT实验表 | blank与相邻重复次序、对齐边界、路径求和损失。本例beta排除当前发射，论文beta包含当前发射，公式不可混用 |
| [PyTorch2.6 CTCLoss](https://pytorch.org/docs/2.6/generated/torch.nn.CTCLoss.html) | Parameters/Shape：log_probs、非blank目标、长度与reduction、zero_infinity；缓存185—230附近，未运行PyTorch或CuDNN | fixed single-sequence loss约定与不可行长度；本例接logits自行log-softmax，无batch reduction，不把None不可行当零损失 |
| Graves2012，[RNN-T arXiv v1](https://arxiv.org/pdf/1211.3711v1) | 第2节输入/预测网络、加性joiner式12—13、前向式16；实际视觉查看物理4页图1及式17—22，末blank与beta/梯度；读取双向声学编码器说明，未复现TIMIT | 原始加性joiner和二维格、末端blank。不是现代非线性joiner或天然流式保证；只对供给向量与logits做梯度示例 |
| [torchaudio2.6 rnnt_loss](https://docs.pytorch.org/audio/2.6.0/generated/torchaudio.functional.rnnt_loss.html) | 缓存129—155：T×(U+1)×V的batch形状、target、blank默认−1、fused_log_softmax、reduction | 本例单序列、blank0、自行log-softmax，与接口默认不同；未执行该库或声明兼容 |
| Radford等，[Whisper ICML2023论文](https://proceedings.mlr.press/v202/radford23a/radford23a.pdf) | 引言680k数据规模与部分分解；第2.2/2.3前端、模型及多任务token，第3.2规范化与WER；实际查看第3页图1/前端、第14页A.1与表5；表5仅检查并非每个数据集单调改善，未逐项采用WER数字或复现 | 模型/任务/长音频启发式脉络。限定数据与评测结论，不能用“zero-shot”省略域、语言、数据条件；数值原型不含真实音频识别 |

## 固定GitHub项目与文件

- usnistgov/SCTK：9688a26882a688132a5e414cadcb4c19b6fffaba，2023-11-27。README开头用途/工具表与标注版本2.4.12已读；完整32行LICENSE.md已读，保留通知/修改说明要求，不简单概括为任何条件都没有。doc/sclite.1的145—170段及距离定义定位：正确/插入/删除/替换权重0/3/3/4，还有替代参考/NULL扩展；我们的单位编辑代价与其权重配置分别展示，不称完整sclite。
- kaldi-asr/kaldi：e02e35f0254bb033fab73d1df99fc34123e31d56，2025-09-22。README开头工具用途及构建文字作定位；COPYING只读前38行版权归属解释，未声称审阅全文364行。src/doc/hmm.dox读取开头Apache说明及Topology段：三发射态、各自self/next、非发射终点、最终退出概率解释与初始化/训练关系。网页hmm.html缓存作发现线索，技术定位优先上述截止提交。
- openai/whisper：86098128c0b4f24f0e2aa2994de830614b474227，2026-08-31。README开头用途与论文/模型卡入口已读，完整21行MIT许可已读。audio.py实际核常数和65—80的pad/trim片段、91—115滤组80/128、133—157的STFT模平方/滤组/后处理；transcribe.py读取196—227重试、293—310跳过、498—507上下文reset，另定位参数说明；tokenizer.py读取142—159前缀及238—240的notimestamps追加。decoding.py虽已缓存但本轮未逐段核读，不拿它支持完整时间戳抑制规则。
- Whisper model-card.md：读10—34表/发布日期、51数据统计段、56—64限制段。卡片称“9 models”却已有turbo行且列出后续版本，不能把开头数目当当前型号总数；发布日期按月记录原版2022-09、large-v2 2022-12、large-v3 2023-11、turbo 2024-09。模型卡的翻译126k/非英98语言与论文125k/96不同，本组不合并成一个精确统计。

全部为公开读取与原创数学实现，没有执行上游脚本、安装模型库、下载权重、复制原论文图或复用上游源码。github-files缓存工具新增于仓库，限制公开仓库、完整40位提交和明确路径，实际7文件成功，指纹可复查。

## 必须在正文解释的版本/定义差异

1. HMM发射是连续密度，可以大于1；本例显式exit使最终似然多一项退出因子，不能混用固定T、beta末行全1的模型。当前程序S×S循环的复杂度O(TS²)，不是利用稀疏性后的O(TS)。
2. CTC先合并相邻重复再去blank，连续两个同标签必须用blank隔开；最低帧数是U加相邻重复次数。我们的beta不含当前发射，所以后验exp(alpha+beta−Z)没有论文原定义下那次除p。
3. RNN-T重复标签不合并、标签不推进时间，最后必须blank；对齐数C(T+U−1,U)，不是忽略末blank约束的另一个组合数。原论文声学网络双向，不能写RNN-T天然流式。
4. Whisper论文称log-magnitude、约−1至1，固定audio.py实际模平方后取log并用峰值−8地板再仿射。静音本例−1.5，大功率可超过1；不是硬clip。当前程序从给定Mel功率起，不声称复现STFT/滤组/整模型。
5. 固定解码代码的avg_logprob<−1重试，与avg_logprob>−1取消skip有等号区别；skip先continue，故不执行后面的prompt reset。初版模拟器遗漏后者，在首次正式测试前修正，旧程序/输出在preflight-011h/revisions/skip-prompt-reset；demo结果未变。
6. 论文A.1提到温度<.5使用前文，固定代码在>.5才reset；本例按代码边界，明示版本。压缩比只是供给的合成诊断，未计算gzip/zlib，也没有把论文用词等同具体压缩实现。

## 原型、数值与下一步

preflight-011h内asr/speech_hmm/ctc/rnnt/whisper_contracts共五模块，60项手算、路径枚举、有限差分、概率流、形状和边界检查首次通过，详见tests-initial.txt。每个完整JSON输出已保存，DERIVATIONS.md记录推导、变量、单位、复杂度、简化与不能支持的结论。后续checkpoint会再次实际执行并绑定当前文件，旧原型不冒充正文验收。

代表结果：ASR micro排序A1/11优于B2/11，macro反转.5/.1；HMM10路径总log似然−5.6090146，Viterbi−6.3891122，EM四步升至.3320661；CTC greedy空串概率.16，标签a聚合.4025；RNN-T均匀T2/U2/V3为3/81，单帧可发aaa后blank；Whisper后处理[-.5,0,1,1.5]和静音−1.5，阈值/上下文失败边界可复算。这些都不是数据集识别成绩。

下一步写五题十篇完整原创中英稿及元数据：ASR按工程模板覆盖问题、数据、非AI基线、前端/模型/解码与评测/成本/错误分析；HMM、CTC、RNN-T按算法模板；Whisper按方法/系统与家族版本脉络组织，完整解释模型而不把局部契约例子称为全模型。至少两项支持实际论点的来源、对应公式和四类解释练习。随后计算图、候选、冻结、页面验收再出版。本轮不改网站、计数或预览标签。
