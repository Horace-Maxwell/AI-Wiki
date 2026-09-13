# 011c：机器翻译与序列学习的限定研究记录

研究/实现日期2026-09-12；首版事实截点仍2026-09-04。单AI作者核读与技术检查，不是人工或独立同行审校。当前正式508主题/1,016正文，本记录和原型不增加出版数。

## 四题边界

| 主题 | 要教会的判断 | 与相邻内容的区别 |
|---|---|---|
| machine-translation | 区分翻译任务、词汇对齐组件、解码和质量评测 | IBM Model 1用于揭示无词序模型的局限，不把它包装成完整翻译器 |
| seq2seq | 跑通不同长度输入输出的训练、梯度和停止条件 | 已出版encoder-decoder讲结构分工；新题提供端到端可变长训练及解码，而非重复定义 |
| teacher-forcing | 正确移位真实前缀，计算掩码似然，区分前缀选择与梯度截断 | 训练目标与实现专题；不复述所有编码器架构 |
| exposure-bias | 区分训练/生成前缀分布、条件误差和可恢复的偏离 | 通过反例判断误差是否累积，不能把一种退化条件宣称为普遍规律 |

已读现有encoder-decoder正文的开头、分解及训练/停止主题范围。后续不能把旧文章换标题重复计数。原型代码完全原创，没有运行上游代码；源论文PDF只在临时缓存，不提交或再分发。

## 来源与真实读取范围

缓存及PDF指纹见[source-downloads-011c.json](source-downloads-011c.json)，目录`/private/tmp/aiwiki-sequence-learning-011c`。下载成功仅代表取得文件；下列范围才是实际核读。

1. **Peter F. Brown, Stephen A. Della Pietra, Vincent J. Della Pietra, Robert L. Mercer. 1993. The Mathematics of Statistical Machine Translation: Parameter Estimation. Computational Linguistics 19(2):263–311.** [ACL元数据](https://aclanthology.org/J93-2003/)，[原PDF](https://aclanthology.org/J93-2003.pdf)。读取layout418–487、528–599的Model 1条件、边缘化及期望计数；实际查看PDF物理第8/10页（印刷270/272页），核对式4/5及13–17。NULL位置0；对齐先验均匀；重复源词占多个位置；词汇行归一化。论文将长度概率ε暂作小常数且承认未归一化；本实现明确条件化输出长度，不能照抄常数后声称所有长度上的规范分布。全文历史归属、其他模型和实验表未核读。唯一局部最大值的检索命中不证明参数唯一，本原型另给不可识别反例。
2. **Ilya Sutskever, Oriol Vinyals, Quoc V. Le. Sequence to Sequence Learning with Neural Networks.** [arXiv v3](https://arxiv.org/abs/1409.3215v3)，首稿2014-09-10，v3为2014-12-14。读layout118–157的§2、式1和193–211的束搜索段，确认可变长映射、编码器/解码器、条件概率乘积、EOS和近似搜索。作者同时提及Cho等人的编码器—解码器工作，不作“首次发明”断言。原文模型为多层LSTM；本例明确改为单层tanh RNN。未完整核验训练配置和BLEU结果，不采用搜索摘要中的性能数字。现有Source `seq2seq-2014`不改动；后续登记若需版本/新范围，新增限定ID或在审校中记录，不悄改旧源对象。
3. **Samy Bengio, Oriol Vinyals, Navdeep Jaitly, Noam Shazeer. 2015. Scheduled Sampling for Sequence Prediction with Recurrent Neural Networks.** [NIPS原PDF](https://proceedings.neurips.cc/paper/2015/file/e995f98d56967d946471af29d7bf99f1-Paper.pdf)。实际读摘要/引言及§2.1模型片段，后补读layout105–144的训练似然/EOS/推断、145–215的§2.4逐词掷币、真实前缀概率ε、线性/指数/逆sigmoid日程及不穿过采样决定反传的说明。先前69–166整段工具输出被截断，不记成完整核读。作者允许采样或argmax，但Huszár的下述推导只分析采样。局部原文关于动态规划等表述不推广成所有模型的结论。尚未复现或完整读取其性能实验。
4. **Ferenc Huszár. How (not) to Train your Generative Model: Scheduled Sampling, Likelihood, Adversary?** [arXiv v1](https://arxiv.org/abs/1511.05101v1)，2015-11-16。读layout180–266的§4.1，并实际查看PDF第4页式2–8及脚注。原PDF标“under review at ICLR 2016”，不能写成已被ICLR录用。重点为两词序列、独立生成前缀而保持原监督目标、理想无限样本分析；全生成前缀极限丢失依赖。式7/8显示排版/下标疑点，且从条件KL到边缘KL需关注与模型无关的常数；不逐字移植其等式。本文另用公平二元有限联合分布直接推导并枚举。作者的广泛立场与受限定的数学结果分开；不将采样分析直接套到argmax或所有抗偏移训练。
5. **Tianxing He, Jingzhao Zhang, Zhiming Zhou, James Glass. Exposure Bias versus Self-Recovery: Are Distortions Really Incremental for Autoregressive Text Generation?** [arXiv v10](https://arxiv.org/abs/1905.10617v10)，初稿2019-05-25，所用v10为2021-09-03，元数据列EMNLP2021。缓存PDF首页题名和四作者已核对。原v1题名不同，2020年的v6被撤回不等于后续v10撤回。读元数据/摘要；补读layout205–275可见的§5、5.1/5.2及6.1片段：同一模型比较数据或模型前缀后的生成，EB-M考察边缘生成分布而遗漏与前缀一致性，EB-C考察下一词条件分布；其真实数据设置使用wiki-103与Transformer-XL。另读350–381可见的图2说明和人工评估呈现顺序。其余混排/被截断方法、实验表和统计没有冒称读全；本文若报道细数必须再回PDF。仅采用开放式生成中的限定研究问题与作者报告的有限/非递增偏离、自恢复假说，不能推广成所有机器翻译或所有模型都没有偏差。原型的二状态递推是另设教学模型，不是复现该论文。
6. **Kishore Papineni, Salim Roukos, Todd Ward, Wei-Jing Zhu. 2002. Bleu: a Method for Automatic Evaluation of Machine Translation. ACL:311–318.** [ACL元数据](https://aclanthology.org/P02-1040/)，July2002、DOI10.3115/1073083.1073135已核。**只读元数据；没有取得/核读BLEU正文，不足以支持具体指标公式或评测结论。** 后续补读或使用已核读的其他评测原始来源。

## 已实现与检查

四个自包含NumPy程序、四个独立测试文件、四份确定性JSON输出在[preflight-011c](preflight-011c/)。`tests-all-four.txt`记录45项通过：翻译11、seq2seq10、teacher forcing12、exposure bias12。算法不是上游代码复用。Python/NumPy版本、输入SHA和结果见[checkpoint-011c-prototypes.json](checkpoint-011c-prototypes.json)。

- Model 1：独立枚举所有小对齐、按给定长度穷举输出归一化、重复位置责任、期望计数、手算EM更新、空句/零概率/未识别参数。手算边缘概率0.21；输出词序互换对数概率相同。
- Seq2seq：所有编码器/解码器参数中心差分，与完整BPTT比较；似然乘积、token加权、空输入、有限候选穷举束搜索、EOS/上限/确定性。玩具训练集合为所有长度0–3二元串15条，700步、隐藏8、种子11，NLL从1.111693到0.002948，训练精确15/15；没有测试集或真实翻译能力声明。
- Teacher forcing：全部参数差分、未来目标不影响较早预测、PAD不改变损失/梯度、BOS右移、EOS、按有效词数归一化与截断梯度对照。两条合成串400步，NLL1.090521到0.205453；相同前向概率下完整/逐步截断embedding梯度L2差0.018125。
- Exposure bias：完整小Markov路径枚举、递推闭式、周期边界、掷币联合分布枚举、条件最优分布及目标比较、零分母比值。ε=.1时20步无恢复偏离0.878423，有ρ=.4恢复为0.1999998；r从0到1时真实第二词NLL从0升到log2。两例都是明确假设下的教学计算，不是语言模型基准。

## 待做

先补机器翻译评测来源，再完成四题独立的完整中英文正文、公式/习题/元数据及图。代码现在只有原型检查，尚未嵌入MDX，未跑正式schema/候选测试、未冻结、未登记发布；不能把45项原型通过写成页面验收。新稿仍需literal-prose AST防花括号表达式检查。旧出版器和011a纠错不得覆盖。
