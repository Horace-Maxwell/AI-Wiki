# 011m：神经音频编解码与语音评测的限定研究

2026-09-13，事实截点2026-09-04。单AI作者核读与计算检查，不是人工或独立同行评审。本组只有研究和两个原创原型；没有正文、图、冻结或出版登记，正式仍544主题/1088篇。相邻的声码器篇讲声学表示到波形，本组codec讲有限比特的编码、传输与解码；metrics讲评测对象、聚合和不确定性，不重复ASR训练方法。

## 主题—来源—实际读取—借鉴与缺口

| 主题 | 来源及位置 | 可支持的知识与边界 |
|---|---|---|
| neural-audio-codecs | Défossez、Copet、Synnaeve、Adi，[High Fidelity Neural Audio Compression v1](https://arxiv.org/pdf/2210.13438v1)，§3.1/3.2/3.3开头，layout120–235；损失局部280–342，325–352重新核读；PDF4页实际查看 | 卷积/LSTM编码器、残差量化、EMA、STE、commitment、码率与loss balancer。没有通读消融/全部实验，不采用听感或实时性能排名，不复现模型 |
| neural-audio-codecs | Zeghidour、Luebs、Omran、Skoglund、Tagliasacchi，[SoundStream v1](https://arxiv.org/pdf/2107.03312v1)，PDF4/5页实际查看，Fig3、Algorithm1及其后码率/码本训练/dropout段 | 24kHz到75帧/s、8层1024码本对应6kbps、逐级残差、训练时随机保留前缀。判别器图可见但训练目标/实验未完整核读；不采用手机CPU或音质成绩 |
| speech-metrics | Taal、Hendriks、Heusdens、Jensen，[A Short-Time Objective Intelligibility Measure for Time-Frequency Weighted Noisy Speech，2010](https://ceestaal.nl/Taal%282010%29.pdf)，首页署名、引言/预处理局部，PDF2页（印刷4215）实际查看式1–5和脚注 | 包络能量归一化、裁剪、中心化相关和跨时频平均；N30/β−15是作者实验选择，不能说普遍最优。原型只输入一条给定频带包络，无完整STOI前端；不混成2011年另一篇期刊论文 |
| speech-metrics | Reddy、Gopal、Cutler，[DNSMOS P.835 v1](https://arxiv.org/pdf/2110.01763v1)，PDF2页实际查看，§2及§3/§4.1开头 | 作者区分SIG、BAK、OVRL，使用人评标签训练CNN预测分数；不是直接的人类听感测量。未核完整模型/性能，没有运行DNSMOS或听音实验 |
| speech-metrics | [jiwer固定源码](https://github.com/jitsi/jiwer/tree/2227002889f20f3fb19d523eeb322732cb67b431)，README、process.py175–215、230–255 | 最小编辑距离、跨句H/S/D/I聚合、空参考约定。原型不是RapidFuzz逐条对齐复刻；不同等成本对齐可有不同错误类型计数 |

4个成功PDF及SHA见[source-downloads](source-downloads-011m.json)、[DNSMOS补充](source-downloads-011m-dnsmos.json)。缓存/private/tmp/aiwiki-codecs-metrics-011m；实际查看5页：EnCodec4、SoundStream4/5、STOI2、DNSMOS2。其余不称视觉检查。PDF/上游图留缓存，不随仓库再分发；落仓库的是原URL/SHA、版本、核读位置、原创解释和计算证据。

## 版本、冲突和不可采用的材料

- arXiv页面核读：EnCodec v1首投2022-10-24，SoundStream v1首投2021-07-07；DNSMOS v1为2021-10-05。固定版本不是后来修订版，发布年不能被本次访问日期替代。
- EnCodec v1说活动码本数是4的倍数，同时列1.5kbps。该24kHz模型75帧/s、每码10bit，1.5kbps需要2层。固定vq.py也按目标带宽除每层带宽向下取整；故按公式解释2层，并指出原文表述出入，不能盲抄“全部为4倍数”。
- EnCodec论文commitment跨层求和；固定实现的wrapper取各层penalty均值，尺度不同。本例另明确用总量化向量的单个commitment，不能声称等同论文目标。
- 固定core_vq.py保留训练梯度警告。逐级量化使用STE时，若残差更新也直接微分，可出现I−I=0；这解释为何不能把推理代码直接当可靠训练器。本例采用总量化向量处一次STE，不运行上游训练。issue25只读问题body，未读评论/维护者处理，不声称问题在所有版本仍未解决。
- EnCodec binary.py注释顺序与实际struct不一致：执行格式`!4sBI`是magic、version字节、JSON长度uint32。按代码解析；本例独立AWC1协议不兼容ECDC。
- SoundStream Algorithm1数学上两处Q_i(residual)表示同一个量化向量；本例每层计算一次再更新，避免把有状态码本更新调用两次。零码固定是本例额外约束，不是论文全体码本必备条件。
- ITU P.835下载端点返回非PDF；另一次浏览转到file_not_found，官方落地页未提取正文，猜测dms路径也未取得。失败见原下载报告。**没有核读P.835规范全文**，不据此规定完整听测协议；仅引用DNSMOS原作者对三维评分的描述。不能把这一限制隐藏成已读ITU标准。

## 固定GitHub和许可

身份/SHA见[仓库记录](github-sources-011m.json)、[4文件](github-files-011m.json)、[带宽代码](github-files-011m-bandwidth.json)。只读资料，不执行上游脚本，不下载模型，不复制代码或图。

**facebookresearch/encodec**：0e2d0aed29362c8e8f52494baf3e6f99056b214f，2023-06-20。MIT LICENSE全文读；README1–120和226至结尾读，中间未读。只核代码许可，未单独确认权重许可。

- quantization/core_vq.py203–232、290–347：EMA更新、STE、detach commitment和残差循环/训练警告；不是完整训练复现。
- quantization/vq.py46–106：每层带宽log2(bins)×frame_rate；正带宽下floor并至少1层；wrapper本身未封顶，实际切片由下层决定。
- compress.py40–82：无梯度编码、模型/原长度/码本数/lm头、可选归一化scale、比特打包或算术编码。未读完整解压程序。
- binary.py1–108：ECDC头和BitPacker低位优先/flush余比特；不据此声称网络协议或健壮解码完整审计。

**jitsi/jiwer**：2227002889f20f3fb19d523eeb322732cb67b431，2026-04-16。README全文件读取；Apache2 LICENSE只读前18行，未做全文许可审查，无代码复用。process.py上述行将RapidFuzz对齐累计成语料统计；v4空参考非空假设的WER定义为插入数量，空/空为0。本例选择N=0时返回None并单列插入数，读者必须看到这一约定差异。

沿用已读来源：SCTK固定9688a26882a688132a5e414cadcb4c19b6fffaba的README/许可和sclite文档局部见[source-evidence-011h](source-evidence-011h.md)，其0/4/3/3加权对齐不同于本例0/1/1/1；Whisper论文规范化局部同见该记录。SI-SDR旧读范围见[source-evidence-011k](source-evidence-011k.md)，本组程序不实现SI-SDR，若正文采用需明确复用范围。

## 原型、检查和后续

[DERIVATIONS](preflight-011m/DERIVATIONS.md)记录两个原型的定义、假设和复杂度。各16项共32检查通过；codec覆盖全部8个encoder替代梯度和8个decoder真实梯度、二进制/边界、率失真反例；metrics覆盖独立递归编辑距离225对小字符串、聚合反转、配对cluster重采样、包络和虚构评分。

测试前发现Lloyd中心可能超出声明的±8参数边界；保留旧程序/输出于preflight-011m/revisions/bounded-centroids，改为box约束下的截断均值，单独测试大潜变量64时仍满足范围。默认训练输出未变；不声称每步重建MSE单调。32项首次运行通过，没有隐藏失败日志。

待办：完成两题四篇原创双语正文、至少8对解释习题及来源登记，从正文程序生成计算图，再按候选schema/测试先行、冻结、全站与真实页面验收推进。当前检查不增加正文或论文导读数量。
