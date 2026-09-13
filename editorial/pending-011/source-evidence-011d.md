# 011d：摘要、问答、阅读理解与自然语言推断

2026-09-12。上一轮实际完成011c四题出版及私有备份6cddc6f975b14ce35d2b43181f770fa6499557cf；本轮在此基础上完成限定研究和四个原创原型。正式仍512主题/1,024正文；原型不计文章。所有核读/编程/检查为单AI作者，不是独立人工审校。

## 分工与缺口

| 主题 | 本题问题 | 主实现范围 | 不能冒称 |
|---|---|---|---|
| text-summarization | 在预算内选什么，如何权衡重复、连贯和忠实性 | Jaccard句图、规范化带重启随机游走、贪心冗余惩罚、单参考ROUGE-1 | 原TextRank权重原样复现、完整ROUGE包、语义/世界事实判定 |
| question-answering | 如何找到证据并给出可追溯答案 | 原创TF-IDF余弦检索加明确位置事实语法；区分支持召回/回答/拒答 | DrQA复现、任意问题理解、相似度为置信概率 |
| reading-comprehension | 给定篇章和端点分数，哪些区间合法，何时无答案 | 联合合法span/NULL规范化、替代标注边缘损失与梯度、字符证据 | 已训练语言编码器、从裸问题自动得到分数、真实SQuAD成绩 |
| natural-language-inference | 前提支持、反驳还是不足以判断假设 | 有限域显式逻辑式枚举，配词集合捷径反例 | 自然语言自动解析、无限域定理、SNLI/HANS语料准确率 |

独立性来自任务和证据单位：句子压缩、跨文档检索、给定篇章区间、句对语义关系。未来正文需覆盖任务全貌，并把上述程序称为明确范围的教学组件，不以玩具例子替代完整领域。

## 原始论文及已读范围

八份PDF及layout文本缓存于`/private/tmp/aiwiki-nlp-tasks-011d`，下载/文本指纹见[source-downloads-011d.json](source-downloads-011d.json)。下载不等于全文阅读；未列出的表格/指标不宣称核读或复现。

1. **Rada Mihalcea, Paul Tarau. TextRank: Bringing Order into Texts. EMNLP2004.** [原PDF](https://aclanthology.org/W04-3252.pdf)。读摘要、§4.1的句子节点/内容重合构图片段；实际查看PDF第2页的§2.1/2.2/2.3，核对加权递推、图建模和迭代误差解释。渲染器曾给Type3字形边框警告，页面实际可读；不把该警告当算法错误。本例用Jaccard边、(1−d)/N规范化重启、dangling行均匀分布，与原文重合/对数长度及(1−d)得分尺度不同。原§4.1具体重合公式尚未逐符号视觉核对，因此不照抄；语料成绩和全关键词提取流程未复现。
2. **Chin-Yew Lin. ROUGE: A Package for Automatic Evaluation of Summaries. 2004.** [原PDF](https://aclanthology.org/W04-1013.pdf)。读开头/§2的ROUGE-N定义、参考分母和重合计数说明（layout26–52可见范围）。原型仅实现单参考unigram计数及明确P/R/F1，未实现多参考聚合、jackknife、ROUGE-L/W/S或原评测包；不以新指标名字冒充官方完整实现。
3. **Joshua Maynez, Shashi Narayan, Bernd Bohnet, Ryan McDonald. On Faithfulness and Factuality in Abstractive Summarization. ACL2020.** [原PDF](https://aclanthology.org/2020.acl-main.173.pdf)。开头题名/作者确认；实际查看第3页、印刷1908页，完整阅读§2.1/2.2对源支持、intrinsic/extrinsic及源外但真实信息的区分。可推得“忠实于给定源”不等于“世界事实正确”，不能把未由源支持的信息一概称为世界事实错误。未核验或复現其模型排名/比例，截取文本中出现的百分比不采用。最初旧式P20-1083网页返回工具内部错误，未被当作本文来源；正确正式URL由缓存PDF题名/作者核实。
4. **Danqi Chen, Adam Fisch, Jason Weston, Antoine Bordes. Reading Wikipedia to Answer Open-Domain Questions. ACL2017.** [原PDF](https://aclanthology.org/P17-1171.pdf)。读摘要、§3.1及§3.2开头（layout178–231可见范围）：检索与段落阅读分工，原系统TF-IDF加bigram哈希、RNN读段落并聚合答案。只采用结构说明；不把本例unigram词向量加规则读者冒充原系统，也不采用原性能对比。正式论文与arXiv首发2017-03-31区分；未来若写精确日期需分别标首发/会议。
5. **Pranav Rajpurkar, Jian Zhang, Konstantin Lopyrev, Percy Liang. SQuAD: 100,000+ Questions for Machine Comprehension of Text. EMNLP2016:2383–2392.** [原PDF](https://aclanthology.org/D16-1264.pdf)。ACL元数据确认题名/作者/2016年11月；读摘要的给定篇章片段答案设定与§6.1的EM/逐题最大参考token-F1说明（layout388–408可见范围）。程序没有声称重现其评测；标注替代span的边缘似然是原创教学目标，不是把评测“取最大F1”改写为论文训练损失。未复现原logistic/神经模型成绩。
6. **Pranav Rajpurkar, Robin Jia, Percy Liang. Know What You Don’t Know: Unanswerable Questions for SQuAD. ACL2018短文:784–789.** [原PDF](https://aclanthology.org/P18-2124.pdf)。读首页摘要及layout47–67：问题相关、篇章含同类型诱饵，但正确答案未由段落给出；需要拒答。论文使用SQuADRUN称呼，不混同原SQuAD1全部有答案设定。未读完整阈值调优/实验条件，不引用其中性能差作为项目结果；本例NULL竞争与阈值是显式自定模型，不是复现其最优阈值。
7. **Samuel R. Bowman, Gabor Angeli, Christopher Potts, Christopher D. Manning. A large annotated corpus for learning natural language inference. EMNLP2015:632–642.** [原PDF](https://aclanthology.org/D15-1075.pdf)。读摘要、表1及§2开头关于实体/事件共指的讨论（layout56–93）。核对三类标注和存在判断/语用背景问题；表中neutral不能被简单改称逻辑contradiction。所有数据数量/人工一致性百分比仅见于发现摘要，未进一步用于正文主张。原型显式有限逻辑式并不等同众包自然语言标签。
8. **R. Thomas McCoy, Ellie Pavlick, Tal Linzen. Right for the Wrong Reasons: Diagnosing Syntactic Heuristics in Natural Language Inference. ACL2019.** [原PDF](https://aclanthology.org/P19-1334.pdf)。实际查看PDF第2页表1和§2开头：词重合、连续子序列和句法成分三种捷径，以及针对失败子类诊断的设计。仅采用方法/反例组织，不把本例词集合判断当作论文全部模型结果。论文部分数字虽在同页可见，未作为本项目复现证据。

工具输出出现过混排截断；以上按真正可见或原页核读范围记录，不把整条sed请求当成完整阅读。8份PDF的原文件不提交仓库、不执行其中代码。

## 官方GitHub参考及许可

指纹与固定URL见[github-sources-011d.json](github-sources-011d.json)。只读说明及许可，未下载语料、模型或执行上游程序。

- **facebookresearch/DrQA**，提交`6d7c1b7087b86cfe9bdf84a279adb58dceada3cd`，提交日期2021-05-18，当前API显示archived。README开头确认官方实现及大规模检索/阅读分工，借鉴系统拆分。GitHub识别返回NOASSERTION；实际读LICENSE全文，软件许可为带非背书条款的BSD。没有据此推断数据/权重许可，也不复制其代码。
- **tommccoy1/hans**，提交`7299f6f657089ce06a0f98e7e81f8d0f5b7741ce`，日期2021-01-27。读README1–34行的数据字段、三类heuristic及评测标签合并；HANS是entailment/non-entailment，明确把neutral和contradiction映射到后者，不能冒称它逐项评测三类。MIT许可文件已读主要授权/署名及免责声明开头。借鉴分子类诊断，不复用模板、数据或模型预测。

## 本轮实际检查与下一步

四份程序及42项检查在[preflight-011d](preflight-011d/)，推导在[DERIVATIONS.md](preflight-011d/DERIVATIONS.md)。摘要11、问答11、阅读理解10、推断10；全部通过。每参数中心差分、独立线性解、有限真值表、字符偏移和失败边界等是真实执行，固定结果及最终输入SHA另见checkpoint-011d-prototypes.json。

接着完成四题完整中英正文与元数据。阅读理解需讲清端点分数从真实语言编码器来的位置，不能让手工logits看起来像学会了问题理解；NLI要区分明确背景理论与自然语言标注；摘要要区分抽取/生成与忠实/事实；问答要涵盖检索失败和证据冲突。稿件之后再配计算图、正式候选、冻结及页面验收。
