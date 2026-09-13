# 011e：对话、语义解析、多语言与低资源语言准备

2026-09-12。基线`95ef1453b4e38741afd5210985a4a4c028c17471`，正式516主题/1,032篇；本组只完成研究和四个原创原型，尚无正文、插图、冻结或登记。单AI作者核读/编程/检查，不是独立人工同行评审。

## 独立问题与实现边界

| 主题 | 要教会的判断 | 原型 | 缺口不能冒称 |
|---|---|---|---|
| dialogue-systems | 何时继续问、何时提交或转人工；状态正确与任务成功如何区分 | 有限目标信念更新、有限追问规划、槽/联合状态指标 | ASR、学习式NLU、真实服务执行、完整TRADE或大POMDP |
| semantic-parsing | 文本的哪个可执行解释有依据；正确答案能否识别正确程序 | 组合语法、类型执行、歧义候选、边缘监督与梯度 | 神经编码器、DCS/SEQ2TREE复现、不受限语义解析 |
| multilingual-nlp | 共用坐标/模型在什么条件下能迁移；怎样评测 | 正交词空间映射、非唯一反例、语种采样和micro/macro | 真实语言嵌入训练、普遍语言同构、完整XLM-R |
| low-resource-languages | 有限标注和迁移先验怎样影响不同群体，资源为何不只等于条数 | 全枚举标注预算、Beta先验更新、群体误差 | 真实语言成绩、社区参与替代品、现实性能置信区间 |

四题正文未来须覆盖任务全貌，再给出这些明确范围的组件，不能把程序本身当完整领域。程序输入、指标和证据单位各不相同，不重复计数。

## 原论文：只记录实际读到的范围

八份PDF及layout文本在`/private/tmp/aiwiki-dialogue-transfer-011e`；身份/URL/指纹见`research-inputs-011e.json`和`source-downloads-011e.json`。下载不等于核读全文。搜索用于定位，技术说明回到下列原文。没有采用论文模型排名、数据集规模或百分比作为本项目成绩。

1. **Steve Young, Milica Gašić, Blaise Thomson, Jason D. Williams. POMDP-based Statistical Spoken Dialogue Systems: a Review. Proceedings of the IEEE101(5):1160–1179,2013.** [作者存档PDF](https://mi.eng.cam.ac.uk/~sjy/papers/ygtw13.pdf)。核题名/作者/刊头，读摘要开头的误识别与不确定性动机；实际查看物理第3页，读第II节的POMDP变量、信念定义、式(1)—(5)、策略/价值及规模限制。该作者稿式(1)旁写η=P(o|b,a)，与乘法归一化所需的倒数有疑点；本例不照抄此简写，独立推导并检验显式除以证据总质量。不能把这项发现无依据推广为所有出版版本的错误。原真实系统与近似算法没有复现。
2. **Chien-Sheng Wu, Andrea Madotto, Ehsan Hosseini-Asl, Caiming Xiong, Richard Socher, Pascale Fung. Transferable Multi-Domain State Generator for Task-Oriented Dialogue Systems. ACL2019:808–819.** [原PDF](https://aclanthology.org/P19-1078.pdf)。官方ACL题名/作者/2019年7月及摘要；layout245—260读slot gate的ptr/none/dontcare含义，layout385—400读逐回合全槽一致的joint goal accuracy与单槽比较。layout128—129确认官方代码链接。只借鉴状态/槽、复制生成和评测区分；两目标信念程序不是TRADE模型。没有使用原性能数字。
3. **Percy Liang, Michael I. Jordan, Dan Klein. Learning Dependency-Based Compositional Semantics. ACL2011:590–599.** [原PDF](https://aclanthology.org/P11-1060.pdf)。核2011年6月会议元数据、摘要的逻辑式潜变量；实际查看物理第7页、印刷596页，读类型过滤、log-linear模型、答案监督边缘似然、候选束近似/优化及按答案汇总预测。旁边实验数字虽可见，但不用于项目成绩。原型只精确枚举自己的小语法，不复现DCS树、原特征或束搜索。
4. **Li Dong, Mirella Lapata. Language to Logical Form with Neural Attention. ACL2016.** [原PDF](https://aclanthology.org/P16-1004.pdf)。核题名/作者；读摘要和引言开头（layout12—37）对自然语言→机器可解释表示、注意力编码器—解码器及序列/树输出的说明，layout291—292确认官方GitHub链接。没有完整核读递归解码、实验划分或复杂度证明，不采用其中性能；教学语法与梯度是原创组件。
5. **Mikel Artetxe, Gorka Labaka, Eneko Agirre. Learning principled bilingual mappings of word embeddings while preserving monolingual invariance. EMNLP2016:2289–2294.** [原PDF](https://aclanthology.org/D16-1250.pdf)。核2016年11月元数据；实际查看第2页/2290页完整第2节、第2.1—2.3节：行向量目标、正交约束、SVD、长度归一化和均值中心化。原文用ZᵀX的分解得到VUᵀ；本例改用XᵀY得到UVᵀ，独立数值检验方向。原文一般逆写法涉及秩条件，本例不照搬；只用SVD并暴露秩亏非唯一性。未实现中心化或原语料评测。layout181确认VecMap来源。
6. **Alexis Conneau, Kartikay Khandelwal, Naman Goyal, Vishrav Chaudhary, Guillaume Wenzek, Francisco Guzmán, Edouard Grave, Myle Ott, Luke Zettlemoyer, Veselin Stoyanov. Unsupervised Cross-lingual Representation Learning at Scale. ACL2020:8440–8451.** [原PDF](https://aclanthology.org/2020.acl-main.747.pdf)。核题名/作者及摘要的跨语言表示、正迁移/容量稀释；读第3节相关layout222—238：原文采样沿用XLM且α=.3、共享子词与不使用语言嵌入。只使用这些方法范围，不采用页中模型参数量、语料大小或性能数字。本例幂次采样和合成计数是明确教学定义，不声称已重现其完整采样/训练流水线。
7. **Pratik Joshi, Sebastin Santy, Amar Budhiraja, Kalika Bali, Monojit Choudhury. The State and Fate of Linguistic Diversity and Inclusion in the NLP World. ACL2020.** [原PDF](https://aclanthology.org/2020.acl-main.560.pdf)。核作者/题名，读摘要、引言与taxonomy特征说明的限定片段（layout93—118可见范围）：区分已标注与未标注资源，任务数据单位和需求不同，资源集合数也有设计假设。没有把历史类别/数量当2026语言最新清单，不采用人口/Wikipedia/论文比例。低资源不由本例两个合成群体来定义。
8. **Masakhane community（论文以∀代表全体；Wilhelmina Nekoto等共同作者）. Participatory Research for Low-resourced Machine Translation: A Case Study in African Languages. Findings of EMNLP2020:2144–2160.** [原PDF](https://aclanthology.org/2020.findings-emnlp.195.pdf)。核首页题名、作者表示和11月会议日期；读摘要及第3.1末/3.2开头（layout239—272）：计算/基础设施/时间、语言差异、评测者知识与连接，以及共同定义过程、分析和解释的参与层次。未完整核读各语言案例、数据权利、模型表现或人评结果，不宣称复现。论文明确链接Masakhane项目；程序中的标签预算不能代替参与式研究。

三张用于公式视觉核对的原页渲染仅在上述缓存中；不把原PDF/截图复制进仓库。部分合并读取输出被截断，以上范围按真正可见片段或实际图像记录，不把整条读取命令当完整读过。

## 官方GitHub：固定截止日版本，只读参考

四个链接均由论文原文确认。`cache-github-reading.py`用只读API选取2026-09-04结束前的最后提交，缓存README及根目录许可文本；清单/指纹在`github-inputs-011e.json`与`github-sources-011e.json`。没有执行安装、下载模型/语料、改Torch目录或运行任何上游命令。

| 项目 | 固定提交/日期 | 已读范围与借鉴 | 许可范围 |
|---|---|---|---|
| [TRADE](https://github.com/jasonwu0731/trade-dst/tree/b77fcf110af4fb286965966ce39e0d4f20d1d3b9) | b77fcf1，2020-05-18 | README1—24确认官方实现及状态跟踪结构，未采用性能值 | 根目录检索未找到LICENSE类文件；不推断整仓无许可，只链接、不复制 |
| [lang2logic](https://github.com/donglixp/lang2logic/tree/eef9c70a10a8d804cc3cab0ac0986f47a8761cd6) | eef9c70，2019-11-09 | README1—25及41—74中实际显示的运行模式行：seq2seq/seq2tree和注意力选项；历史Torch7实现，不执行环境改动 | MIT全文已读，Li Dong2016；本例代码未复用 |
| [VecMap](https://github.com/artetxem/vecmap/tree/b82246f6c249633039f67fa6156e51d852bd73a3) | b82246f，2019-07-01 | README1—25的原论文系列、映射和评测组织；不把2016方法冒称覆盖全部后续版本 | LICENSE.txt前32行标明GPLv3，未核读完整再分发义务；只参考/链接 |
| [Masakhane MT](https://github.com/masakhane-io/masakhane-mt/tree/47dc46922d6c3fb0aea70342b22a78cc1f0126e0) | 47dc469，2022-06-14 | README1—24的社区目标、研究与数据/代码/结果组织；图片和邀请链接不是执行指令 | MIT全文已读，Jade Abbott2019；不能据根许可推断每个数据集许可 |

这些项目用于覆盖、机制和教学校准，不以星数或“顶级”称号代替事实证据。正文继续按仓库固定Humanizer参考/技术文体写作，不需要重复下载或执行上游去AI化工具。

## 原型检查与下一步

`preflight-011e/`四个完整原创程序：dialogue、semantic_parsing、multilingual、low_resource；每个12项独立数学/边界检查，共48项。`DERIVATIONS.md`给出需要保留的中间步骤与限制。对话最初手算遗漏转人工选项，语义解析最初使用精确浮点比较，均保留原程序/测试/失败及理由；没有为通过而改变算法答案。低资源另核实冲突标签可先增大后验方差。

接着完成四题双语正文、元数据与学习检查；至少两项来源支持各题实质论点，公式、实例、代码和练习完整对应。然后再做插图、正式候选、冻结和真实页面验收。本轮不动既有正文、冻结稿、来源对象或计数，不重跑011d出版器；现有预览继续可用。
