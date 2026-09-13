# 011k：语音增强与音源分离研究

2026-09-13；事实截点2026-09-04。真实核读与未读范围分别记录，不将下载/搜索当通读，不运行上游源码。只做原创解释和程序，未复制论文图或外部程序；原PDF、源码留临时研究缓存，不随仓库再分发。生产仍538主题/1076正文。

## 主题—来源—借鉴点—缺口

| 主题 | 原始来源与实际范围 | 借鉴与限制 |
|---|---|---|
| speech-enhancement | Boll1979，CMU课程托管8页原扫描；期刊pp113–114的背景/II.A–F及p115半波整流局限段，关键p114实际查看 | 平稳噪声、非语音校准、幅度相减/混合相位、半波整流；不采用直升机实验成绩，也未核完整后处理/结果 |
| speech-enhancement | Valin作者托管rnnoise_mmsp2018.pdf，摘要、§II信号模型、完整p2的带结构/pitch/特征；§III架构、训练目标/静音忽略及平滑开头 | 混合DSP/RNN、20ms/10ms、22带42特征为2018设计；p2实际查看；未核整套训练数据/复杂度/性能实验，现代固定代码不等同旧模型 |
| 两题 | Le Roux/Wisdom/Erdogan/Hershey arXiv1811.02508v1，§2.1–2.3投影定义与尺度局限、§3.3的Wiener公式/条件；p2实际查看 | SNR与SI-SDR、单标量投影和滤波器容忍范围区别；没有复现作者损坏信号实验或采用排行榜数字 |
| source-separation | Kolbæk/Yu/Tan/Jensen arXiv1703.06284v1，PDF标题为“Multi-talker Speech Separation and Tracing with Permutation Invariant Training of Deep Recurrent Neural Networks”；§III掩码/目标、§IV配对指派及§V全话语一致性段 | 页面搜索标题不同于v1正文，文章引用固定v1题名；p3实际查看IRM/IAM/PSM；未核§VI数据与成绩，不采用“约20%负掩码”样本比例 |
| source-separation | Luo/Mesgarani arXiv1809.07454v3（2019-05-15修订，首版2018-09-20），§II.A–C编码/掩码/解码与III.C投影/去均值/uPIT段 | p2实际查看；作者稿不保证与最终期刊完全一致。图1说明和TCN路线只作架构定位，不采用成绩或实时预算；未读所有层归一化公式/消融 |

下载报告[source-downloads-011k.json](source-downloads-011k.json)只证明PDF和layout文本取得。缓存/private/tmp/aiwiki-enhancement-separation-011k；五张关键PDF页实际查看，其余页面不称视觉核读。

## 固定GitHub项目

- xiph/rnnoise：70f1d256acd4b34a572f999a05c87bf00b67730d，提交2025-02-22。完整README及COPYING核读；三条款BSD，GitHub为便利镜像、主要源码GitLab。README指明raw 16-bit mono48k输入输出而非WAV，模型不在Git会由构建脚本下载；本次未构建或下载模型。固定src/denoise.c第445–512行实读：带归一化、delayed谱、0.6保持/能量补偿、pitch与网络调用边界；未通读特征和RNN实现。
- asteroid-team/asteroid：fce87469132760fbab41c20616ea0f0e079aad38，提交2026-05-13。MIT全文核读；README1–31和75–115的定位/教程/配方范围，只作发现路线。losses/sdr.py35–81实读：pairwise投影、默认去均值、EPS加在三个位置以及负对数损失；不把另一个SingleSrc构造器的行为混入。pit_wrapper.py80–130、197–229、270–320实读：pairwise平均、源数<=3走穷举、更多源Hungarian、定制归约可改变路径。conv_tasnet.py1–38和98–132只读类契约/组件连接，没执行模型或依赖。

取得范围和SHA分别见[github-sources](github-sources-011k.json)、[github-files](github-files-011k.json)；没有复制外部源码进教学程序。Asteroid归因注释指向其他仓库，本次未借用代码，无需冒称核过所有传递许可。

## 核验时保留的差异

1. Boll是幅度相减，功率和Wiener推导另行表达；噪声相加是复数运算。2018 RNNoise带比公式在任意相干干涉下可能超过1，不能把其有界目标描述当普适代数定理；程序显式展示原比与裁剪。
2. Conv-TasNet v3式2写xU但U维度为N×L；原创稿若采用行向量应写xU转置，不能复印维度不一致。去均值去除DC，尺度不变由投影比得到。其unit-sum约束并非所有配置强制；小模型softmax和1只是教学选择。
3. uPIT v1 IAM/PSM公式分母印为|Y_s|，上下文定义Y为混合谱；原创稿统一Y并给定定义。块级最优标签不保证整话语一致，原型反例分别计分。
4. Asteroid PIT docstring的“<3”与分支实际“<=3”不同，以实读代码条件为准。教学K<=4全穷举，不声称执行Hungarian。Asteroid在参考能量/残差能量/log中加EPS；教学SI-SDR返回显式退化状态，不假装逐点等同库损失。

## 原创实现和证据

[DERIVATIONS](preflight-011k/DERIVATIONS.md)记录假设、公式、复杂度、真实数字和未覆盖功能。enhancement.py实际处理校准/噪声混合波形、三增益及逆变换；separation.py实际训练整段Fourier掩码线性模型、重建多个波形、PIT与SI-SDR。它们是低维教学示例，没有真实语音质量或新说话人泛化证明。

每题16项共32检查实跑：重建/窗覆盖/增益手算/校准失配、相关噪声反例、带比裁剪、复数投影、全部排列、轨道中途交换、零/正交/尺度情况、奇偶长度Parseval、权重有限差分和训练下降。初轮全部通过；数值复算和最终输入SHA由checkpoint绑定。尚无011k双语正文或图，不能计出版或论文导读。
