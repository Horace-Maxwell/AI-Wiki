# 接续：上下文词表示正文与计算图

2026-09-08。新增完整上下文词表示双语稿，来源仅使用此前核读的ELMo方法、BERT输入/§3.1与固定bilm/elmo.py。本轮再次确认ELMo前16行作者/标题，复核138—175行的方向模型与标量层混合；此前方法页视觉核读继续适用。长合并输出有截断，未将经过但未核查的语料/成绩段落当成新实验依据。三项新增Source ID限定到实际核读范围，不改既有Source对象。

正文明确区分方向参数共享与输入/输出表绑定、预测前状态与读词后表示、固定长度映射词表概率与未归一化乘积、冻结默认等权混合与真正任务训练。模型实查15数组/154参数，差分夹具55参数，避免沿用其他题的数字。实际距离和损失来自当前正文程序，不把变化量叫语义质量。

五题20张计算图由独立仓库脚本执行当前MDX得到，没有复用论文图片。图中树/弧/实体跨度/条宽/轨迹点均有对应计算检查；数值与视觉问题范围见figures-010ac/README.md。原资料未再分发，上游代码未运行，正式生产数不变。

---

以下为此前限定研究记录。

# 010ac 接续核读：三篇新稿的证据范围

2026-09-08；本轮已有 NER、成分与依存三题完整双语稿，状态与检查见 [稿件索引](drafts-010ac/README.md)。早期发现及下方旧核读记录原样保留，本节说明新增范围。

- Penn Treebank PDF：本轮读文本1—65的引言及418—461的§4.1—4.2开头，支持自动分析后人工修正、拼接未连接结构及实际标注选择的说明。已不再局限于标题/作者；没有全文统计/标注手册审计，不采用原规模与性能数字，也未取得树库数据。
- Collins PCFG课程副本：新增读368—410行§3.3的规则计数MLE与CNF过渡；另复核273—315和443—485的定义/区间解释。最大树与inside的先前核读继续适用。本文用自己的树、推导与概率反例，未宣称进行一般PCFG转换。
- NER：复核原论文92—155行的得分/归一化，CoNLL100—160的标注与精确匹配，并读两文前15行确认作者。原先§2.4 IOBES核读继续适用。两栏中经过的排名表不算已复核，不采用其成绩。
- 新增 [McDonald等2005原论文](https://aclanthology.org/H05-1066.pdf)：ACL元数据确认作者、2005年10月、523—530页；下载SHA和提取结果在source-downloads-010ac-dependency.json。缓存文本分段读取85—100、125—170、171—205，合并输出部分被截断后另读146—166及197—221；实际用于正文的是§2.1弧相加、§2.2.1有向图/环处理及朴素立方与优化稠密平方的区别、§2.2.2投射DP比较。中间示意图仅见提取文本，未视觉检查，不复述图中具体数值。没有运行MST、训练或基准。
- Eisner：既有算法与PDF页图核读继续适用，本轮读前12行核作者/标题。本文采用自己的左侧root0和单根孩子规则，不冒称论文原模型复现。

梯度检查记录的参数计数更正为45，证据与原件见 [纠错记录](../corrections/010ac-crf-parameter-count/README.md)。这不改变20项NER原型测试及其实际遍历范围。新增三题只增加限定来源ID，不改变旧生产Source对象。

---

以下为此前核读记录；涉及“尚未读”的状态，以本节明确新增的范围接续。

# 010ac：结构化 NLP 与上下文表示的限定研究

访问与记录日期：2026-09-08；事实截点：2026-09-04。下载位置及 SHA 在 `source-downloads-010ac.json`、`source-downloads-010ac-bert.json`、`github-downloads-010ac.json`。缓存位于 `/private/tmp/aiwiki-structured-nlp-010ac`；不分发原 PDF 或上游代码。早期 `discovery-010ac.json` 仅记录发现阶段读取，不修改成全文阅读证明。以下记录接续该阶段。

## 主题—来源—借鉴点—缺口

| 主题 | 原始资料与实际核读 | 用途与明确限制 |
|---|---|---|
| contextual-embeddings | [ELMo，N18-1202](https://aclanthology.org/N18-1202.pdf)，缓存文本 60—195 行；查看 PDF 第 3 页（印刷 2229） | §3.1—3.2 双向语言模型、方向间共享输入/输出参数、层权重 softmax 与独立 gamma；未核完整训练配置和结果表。教学实现为两层 tanh，不是字符 CNN 或投影 LSTM。 |
| contextual-embeddings | [BERT，N19-1423](https://aclanthology.org/N19-1423.pdf)，文本 1—25、195—275 行 | 作者和标题、输入表示、§3.1 MLM/NSP。15% 是被选预测的位置，80/10/10 是这些位置的替换策略，不是对所有位置分别取比例；不把双向 LM 乘积解释成 BERT 或归一化句子概率。结果与附录未审查，BERT 未实现。 |
| part-of-speech | [TnT，A00-1031](https://aclanthology.org/A00-1031.pdf)，文本 45—137 行；查看 PDF 第 1 页（印刷 224） | 二阶标签转移、词发射、边界、MLE 和插值，以及后缀方法开头。教学程序是一阶、加性平滑和 UNK；不是 TnT 的三元插值、后缀与 beam 完整实现。未核基准成绩。 |
| named-entity-recognition | [Lample 等，N16-1030](https://aclanthology.org/N16-1030.pdf)，文本 92—210 行；查看 PDF 第 3 页（印刷 262） | CRF 整条序列得分、归一化、动态规划与 §2.4 IOBES。论文分母包括无效标签序列；本例默认 BIO2 硬约束改变了模型支持集。关闭约束仍使用 BIO2 标签表，不自动成为 IOBES。未完整复核 LSTM/字符网络及实验。 |
| named-entity-recognition | [CoNLL-2003，W03-0419](https://aclanthology.org/W03-0419.pdf)，文本 65—160 行 | §2.3 的 IOB1 规则、非嵌套实体及 §2.4 精确实体匹配 P/R/F1。没有采用交错表中的语料规模或排名；没有运行官方 conlleval，教学评测显式说明其边界与空分母约定。 |
| dependency-parsing | [Eisner，C96-1058](https://aclanthology.org/C96-1058.pdf)，文本 256—321 行；查看 PDF 第 4 页（印刷 343）补 OCR 歧义 | 跨度与签名的自底向上立方时间分析、无环/单父/不交叉约束。原文 EOS 根在右，本例虚根 0 在左；弧分数已给定，不复现联合词性/概率模型 A/B/C。 |
| constituency-parsing | [Michael Collins PCFG 课程讲义的 Cornell 副本](https://www.cs.cornell.edu/courses/cs5740/2016sp/resources/collins_pcfgs.pdf)，文本 273—315、443—532、669—725；查看 PDF 第 13 页 | 局部归一化、树概率乘积、CNF、最大概率 CKY/backpointer 和 inside 求和。副本的准确发表日期未证实；不从课程路径推定年份。局部归一化不保证有限树总质量为 1，本项目另给分枝反例。 |
| POS/句法后续线索 | [Penn Treebank，J93-2004](https://aclanthology.org/J93-2004.pdf)，仅前 15 行 | 只确认标题与作者；尚不能支持具体标签集、标注规范或规模断言。 |

双栏文本可能将两栏相邻输出。表中范围表示实际读到的对应方法，不意味着每个经过的结果表都已核验。ELMo Notes 原链接返回 404；Collins 原入口失败后使用同作者课程副本。原论文的边界符号或 OCR 不清处，在正文重新定义一致符号，不能盲目复制疑似缺项公式，也不据此宣称完成原文勘误。

## 固定 GitHub 实现

提交通过截至截点末的 GitHub 提交查询定位，时间、下载 URL 与文件 SHA 见下载清单。根许可证 API 与文件前 12 行显示三者为 Apache-2.0；这不是全部文件、语料或权重许可审计。未运行任何上游程序，也未将其代码复制到原创教学实现。

- [allenai/bilm-tf 的 elmo.py](https://github.com/allenai/bilm-tf/blob/7cffee2b0986be51f5e2a747244836e1047657f4/bilm/elmo.py)：实际读 1—115 行完整文件。`weight_layers` 学习 softmax 层权重与自由 gamma，可选 layer norm、只取顶层和 L2。softmax 前加到每项的同一常数不改变权重。本例不做 layer norm，gamma 不限制为正；不由此声称已审查上游 LM 训练代码。
- [NLTK HMM](https://github.com/nltk/nltk/blob/fce04f99cadcc8cf93312b5f8336f5098d40890e/nltk/tag/hmm.py)：读 386—428 的缓存 Viterbi、707—780 的前向/后向与 1070—1130 的监督计数。该路径使用初始分布、标签转移和发射，Viterbi 终止直接取最后状态最大值；本例显式加入 EOS 因子。前后向调用 `logsumexp2`、后向终值 `log2(1)`；不据此把其他模块全部认证为某种数值约定。未运行 NLTK，也未审查无监督训练等其余范围。
- [glample/tagger model.py](https://github.com/glample/tagger/blob/1c9618889fb89500cc5e70c45c27859b89d44449/model.py)：读 277—317。顶部 CRF 代码使用扩展转移表、有限的 −1000 边界填充、金路径得分和 `forward` 归一化调用。未读该 helper，不把有限哨兵称为数学上的负无穷，也不声称源码与本例硬 BIO2 约束等价。
- [同提交 loader.py](https://github.com/glample/tagger/blob/1c9618889fb89500cc5e70c45c27859b89d44449/loader.py)：读 32—53。`update_tag_scheme` 调用 IOB2 规范化和可选 IOBES 转换；未读 helper，本项目独立实现并用显式案例验证 IOB1→BIO2。

## 当前计算证据

`preflight-010ac/validation.json` 绑定五程序、五组测试及真实输出，合计 86 项。各题以枚举、有限差分、已知分数、逆序/常数平移性质和失败输入作为检查依据，而非只复制动态规划逻辑。语义质量、真实树库成绩、MDX、翻译、图和正式出版尚不在此证据范围内。

接续：part-of-speech 已写完整双语稿，另读 TnT 文本 1—24 行确认标题和作者，并对照 45—90 行模型与边界讨论；其 24 项直接 MDX 检查另存，不混入上述 86 项原型结果。其余四题仍待正文。补充所需的新主张来源后再使用。真实 metadata、schema、MDX、正式路径测试均在冻结前检查。历史下载、原始失败和旧阅读范围继续保留。
