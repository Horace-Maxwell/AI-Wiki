# 当前续做位置：第6批已完成

全站300主题/600正文；本批50篇均完成记录范围内的写作、翻译和单AI技术检查。下一批见[第7批续做](../pending-007/NEXT.md)。以下保留本批历次编辑记录，不作为当前待办。

# 第6批续做

首四篇已出版，全站254主题/508正文，第6批4/50。下一组按docs/batches/006.json：semi-supervised-learning、survival-analysis、learning-to-rank、active-learning。

先核验每篇至少两项有效一手资料，选可独立核对的小算例，再写两语、实际执行、绑定SHA、统一构建。尚未完成下一组来源核验，不把目录或来源卡计作文章；继续保留全部旧正文与编辑快照。

已定位但尚待正文核验的下一组来源：

- Zhu/Ghahramani《Learning from Labeled and Unlabeled Data with Label Propagation》，作者托管https://pages.cs.wisc.edu/~jerryzhu/pub/CMU-CALD-02-107.pdf。搜索摘要标June2002，需实读模型与迭代条件，不能把抓取时间当出版日期。拟用带固定标签的链图，解析调和解对照迭代，并展示错误图结构造成负迁移。
- 生存分析可从Stanford STAT331 Kaplan–Meier讲义和ISLR第11章作者官网查起，尚未核验具体原文URL。拟用事件/删失并列时刻的精确乘积极限，注明风险集和同刻处理约定，展示把删失当事件的错误。
- RankNet官方入口https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/。摘要定位MSR-TR-2005-06与August2005，论文会议/报告日期须分别实查。拟从成对logistic损失、分数平移不变性和梯度有限差分入手，与按查询评测分开。
- Settles《Active Learning Literature Survey》作者托管https://burrsettles.com/pub/settles.activelearning.pdf，大学档案https://minds.wisconsin.edu/handle/1793/60660。发现记录2009/TR1648；需实读版本日期与不确定性查询假设。拟用有限阈值假设空间穷举标签查询，比较查询代价与随机选择，不宣称不确定性抽样普遍最优。

2026-09-06完成更新：上述四篇现已出版，累计258主题/516正文，第6批8/50。Zhu报告原PDF乱码已通过查看实际页面核对；Settles使用更新2010-01-26版、保留其建议引用年2009；RankNet原PDF第3节与2010综述第3–4节实读；KM使用实读Stanford讲义，原始1958 DOI本次获取失败，未声称原文实读；Hanneke固定v1.1封面与引言实读。

下一组按清单推进multi-label-learning、multi-task-learning、transfer-learning、domain-adaptation，再接artificial-neuron、multilayer-perceptron、universal-approximation、sigmoid-tanh。先设互不重复的问题与独立小算例：多标签的逐标签与整样本评价、多任务共享带来的帮助与负迁移、迁移中的冻结/微调与目标域评测、领域自适应的分布假设及重要性比。来源尚待核验，不提前填checked。别名元数据必须是string[]，不要再次写成{en,zh}对象。

下一组已定位的一手材料（仅发现摘要，正文仍待逐节核验）：
- Zhang/Zhou多标签综述：https://www.lamda.nju.edu.cn/publication/tkde13rev.pdf，稿件与期刊年份须区分；先核对定义和评价指标。
- Caruana多任务论文：https://www.cs.cornell.edu/~caruana/mlj97.pdf，先核对共享表示、相关任务与实验边界。
- Pan/Yang迁移综述：https://home.cse.ust.hk/~qyang/Docs/2009/tkde_transfer_learning.pdf，检索页显示accepted/future issue稿，不把路径2009当最终期刊年份。
- Sugiyama/Krauledat/Müller2007 IWCV：https://www.jmlr.org/beta/papers/v8/sugiyama07a.html，JMLR8(35):985–1005。摘要明确P(X)变、P(Y|X)不变；正文尚待读，不照搬“唯一可用方法”等特定语境结论。

2026-09-06第三组完成更新：四篇已正式出版，全站262主题/524正文。多标签采用作者综述及固定scikit-learn1.7指标文档；多任务用Caruana原文和原创耦合均值风险；迁移用Pan/Yang接收稿及Yosinski固定v1；领域自适应用Sugiyama2007原文的已知比值假设与原创条件漂移反例。Ben-David2010作者页定位ML10.pdf但访问失败，未冒称读到原文。

下一组按清单：artificial-neuron、multilayer-perceptron、universal-approximation、sigmoid-tanh。避免重复已发表perceptron与历史卷：人工神经元讲仿射、偏置、激活与生物类比边界；MLP讲层组合、形状、参数和非线性表示；通用逼近写清存在定理的域/范数/激活假设，不许偷换成训练保证；sigmoid/tanh讲稳定求值、导数与饱和，和后续ReLU、GELU/SiLU分开。来源与算例仍待准备。

下一组来源准备：已有source id d2l-activation-functions指向https://d2l.ai/chapter_multilayer-perceptrons/mlp.html，可复用但需读当前适用段落；另定位Deep Learning第6章https://www.deeplearningbook.org/contents/mlp.html。Cybenko原始论文扫描在大学课程托管https://web.njit.edu/~usman/courses/cs675_fall20/10.1.1.441.7873.pdf，当前只实读检索提供的首页：MCSS1989,2:303–314，收到1988-10-21、修订1989-02-17；不能混作发表日。连续sigmoidal、单位立方体上的连续函数、一隐层有限和的密度结论已定位，定理正文与证明仍待实读。不要用有限网格测试冒称证明任意连续函数的统一逼近。

2026-09-06第四组完成更新：上述四篇已正式出版，全站266主题/532正文，第6批16/50。Cybenko物理3–6页（印刷305–308）实际读到定义、定理1、引理1及证明、定理2；严格区分连续目标一致逼近与其他误差意义。D2L5.1.1.2–5.1.2.3及Deep Learning第6章开篇、6.2.2.2、6.4.1已读相关段落。教科书宽泛“任意函数”不能当不带范数/连续性条件的正式定理。旧source条目未改。

下一组按清单：relu、gelu-silu、forward-pass、binary-cross-entropy。ReLU需说清0处不可微及实现约定，不能沿用D2L“输入可能永远不是0”作为理由；拟用死单元/负半轴与Leaky/PReLU对比。GELU/SiLU需原论文及固定公式/近似、导数检验。前向传播做批量形状、缓存与独立标量参照；BCE深化伯努利似然、批量reduction/标签权重和损失从logit计算，避免只复制sigmoid篇的局部导数例子。来源及新算例尚待研究，不提前计入checked。

下一组可复用的已存来源ID与版本：silu-rl-original(arXiv1702.03118v3)、gelu-original(1606.08415v5)、swish-activation-search(1710.05941v2)、he-rectifier-initialization(ICCV2015官方PDF)。旧记录已有其历史核对范围，下一组需重新定位适用正文并核对拟采用的导数/近似；保持旧来源对象不变。dl-feedforward-networks作者官网HTML临时文件/tmp/aiwiki-dl-mlp.html与文本/tmp/aiwiki-dl-mlp.txt可复用已读部分，6.3隐藏单元段落仍需按新主题细读。不要再次在线抓取同一4MB章节后才发现web上限。

2026-09-06第五组完成更新：四篇已正式出版，全站270主题/540正文，第6批20/50。原稿ReLU损失跨零点不光滑，已经删除错误的全局Lipschitz下降论据，改用实际精确序列核对；BCE连写0<η<1在MDX被当JSX，改成双语行内KaTeX，最终八正文严格渲染通过。前向程序先转float64再检查幅度，防止int64最小值取abs溢出绕过上界，已有针对性用例。后续渲染与出版必须用&&串联，不允许渲染失败后仍执行集成脚本。英文空格处理保护D2L专名。

下一组按清单：initialization、xavier-initialization、he-initialization、vanishing-gradients。初始化讲打破对称与随机种子/分布的区别；Xavier明确线性化、独立、零均值、fan_in/fan_out及折中；He明确ReLU二阶矩不是方差，前向/反向与模式；梯度消失用链式乘积和奇异值路径，不将单层斜率当整个网络保证。先查已存source id与正文，避免重复激活总览/随机种子/本组；独立算例和适用论文位置仍需准备。

下一组来源发现（本轮只核对PMLR题录/摘要，尚未读论文推导）：Glorot/Bengio2010，PMLR9:249–256，https://proceedings.mlr.press/v9/glorot10a.html，原PDF链接http://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf。页面BibTeX会议May13–15与RIS日期2010/03/31不同，不要编具体发表日。Pascanu/Mikolov/Bengio2013，PMLR28(3):1310–1318，https://proceedings.mlr.press/v28/pascanu13.html；梯度链和充分条件需读正文，摘要只作发现线索。He2015已有source id，其第2.2节初始化推导仍待新篇细读，当前ReLU篇只用第2.1节。

2026-09-06：第六组完成，全站274主题/548正文，第6批24/50。严格渲染通过后才集成。He初稿补齐实际Gaussian sampler，不把moment审计冒充初始化器；sigmoid链公式使用纯数学条件，避免英文说明留在中文公式。下一组：exploding-gradients、gradient-clipping、minibatches、epochs-steps。梯度爆炸区分矩阵方向与有限步放大；裁剪区分global norm/value/逐层，不能冒称修复已溢出的梯度；小批量讲无偏条件、方差和不放回相关性；epoch/step讲batch尾部、drop_last、梯度累积与优化器步数。新例子尚待准备。

后续可复用的已读来源：pascanu-rnn-gradients-2013官方PDF第1—2.1节已读梯度乘积；梯度裁剪方案第3节本组未细读，须新篇核验。D2L第5.4.1.2有放大例子，但不能用一次随机矩阵大数输出代替方向/范数分析。小批量与epoch/step应另外查优化教材及固定数据加载器文档，不按某个框架默认值推成通用定义。

2026-09-06：第七组完成，全站278主题/556正文，第6批28/50。暂态矩阵t32的分量为1/4194304，初稿数字误差由实际递推/闭式对照修正，未进入正式错稿。两语公式用WR/WOR和d/f策略变量代替未译说明；严格渲染通过后才集成。下一组weight-decay、dropout、early-stopping、batch-normalization。权重衰减区分普通SGD下L2等价与自适应解耦；dropout区分训练掩码/期望和非线性推理；早停使用验证规则与恢复最佳状态；BN说明训练/推理统计、方差分母、epsilon和小批量依赖。先检查已存source id及旧正文，不重复概念总览，准备独立算例。

下一组来源发现（本轮只读题录/摘要，正文仍需核验）：dropout原JMLR页https://jmlr.org/papers/v15/srivastava14a.html，Srivastava/Hinton/Krizhevsky/Sutskever/Salakhutdinov，15(56):1929–1958,2014。BN原PMLR页https://proceedings.mlr.press/v37/ioffe15.html，Ioffe/Szegedy，37:448–456,2015。不要把BN标题中的internal covariate shift直接写成已确定的唯一机制，需区别作者解释与后续研究。已有adamw-2019固定1711.05101v3和dl-regularization第7章来源，可复用旧对象，按新篇重新记录实际读取位置。下一组实现尚未开始，不计入完成数。

2026-09-06：第八组完成，全站282主题/564正文、539来源，第6批32/50。权重衰减限定SGD等价及系数约定；Dropout穷举掩码、期望损失和非线性反例；早停实际在epoch4停止并恢复epoch2；BN区分有偏前向与无偏批方差的运行更新，用有限差分核对跨样本雅可比。严格渲染通过后才出版。下一组layer-normalization、group-normalization、residual-connections、skip-connections。应分别建立归一化轴/样本独立性、小组统计、残差分支及路径梯度的原创算例，避免残差与跳跃连接重复文章；未做来源核读前不计完成。

下一组来源发现（仅作续做线索，未计入出版）：
- Layer Normalization，Jimmy Lei Ba/Jamie Ryan Kiros/Geoffrey E.Hinton，arXiv1607.06450v1，2016-07-21。实际读摘要：单样本层内统计、逐时间步处理、训练/测试相同运算。https://arxiv.org/abs/1607.06450v1 ；仍需读原文定义与适用范围。
- 固定PyTorch2.8 LayerNorm正文已读：normalized_shape的最后D维统计，有偏方差，每元素gamma/beta，训练评估均用输入统计。https://docs.pytorch.org/docs/2.8/generated/torch.nn.LayerNorm.html 。GroupNorm文档只发现地址，正文仍需读：https://docs.pytorch.org/docs/2.8/generated/torch.nn.GroupNorm.html 。
- Group Normalization，Yuxin Wu/Kaiming He，ECCV2018 pp3—19。官方摘要与第3节开头搜索摘要已读，原算法/组轴仍需定位：https://www.ecva.net/papers/eccv_2018/papers_ECCV/papers/Yuxin_Wu_Group_Normalization_ECCV_2018_paper.pdf 。不要把摘要特定ResNet50/ImageNet小batch数字当普遍结论。
- Deep Residual Learning for Image Recognition官方CVPR2016 PDF已发现，未读定义：https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf 。
- Identity Mappings in Deep Residual Networks，He/Zhang/Ren/Sun，arXiv1603.05027，初稿2016-03-16，v3为2016-07-25；摘要说明identity skip及加法后identity的传播分析，公式仍需核读：https://arxiv.org/abs/1603.05027v3 。分清2018年另一篇Learning Strict Identity Mappings，不能误认成此文。

2026-09-06：第九组完成，全站286主题/572正文、546来源，第6批36/50。层归一化区分token特征轴与时间特征轴；组归一化区分统计集合和仿射共享；残差用真实拟合及初始函数匹配对照；跳连用完整线性DAG反向累加/路径枚举展示抵消。下一组parameter-sharing、embedding-layers、receptive-fields、pooling。参数共享需要累计同一参数的多处梯度，嵌入表区分查表/one-hot矩阵乘法及稀疏更新，感受野区分理论支持与有效贡献，池化区分max/mean与padding/反向分配；先读实际来源，再写独立模型，不重复卷积篇。

下一组来源线索与已读范围：
- https://docs.pytorch.org/docs/2.8/generated/torch.nn.Embedding.html ：固定2.8正文已读，lookup table、(V,D)权重、输入索引和附加D输出轴、padding_idx不贡献该操作梯度、scale_grad_by_freq、sparse、max_norm前向原地改权重。不要把“padding不贡献梯度”扩大为任意优化器/权重衰减下自定义非零pad永不变。未实际运行PyTorch。
- https://www.deeplearningbook.org/contents/convnets.html ：web打开内部错误，正文尚未读取；可用作者官网HTML按第9章参数共享/池化位置有界提取，先检查临时目录是否已有文件。
- https://distill.pub/2019/computing-receptive-fields/ ：已发现并打开，尚未读取作者、公式和支持范围；下一步核对理论感受野递推、padding/stride和多路径对齐，勿先写有效感受野实验结论。
- https://docs.pytorch.org/docs/2.8/generated/torch.nn.AvgPool2d.html ：只打开地址，正文尚未读；应核对ceil_mode、count_include_pad及divisor_override；MaxPool固定2.8及重复最大值梯度选择仍需另查，不假定不同框架一致。

2026-09-06：第十组完成，全站290主题/580正文、552来源，第6批40/50。共享权重不等于相等副本；嵌入散射累加并明示填充损失掩码；感受野区分包围跨度/潜在结构/实际导数；池化明确分母、首最大值平局政策及位移反例。下一组rnn、bptt、lstm、gru。需区分循环前向、时间展开反向、原始LSTM与含遗忘门的后续变体、GRU公式约定。已存pascanu-rnn-gradients-2013可复用相关来源，具体新来源和原公式仍需核读；不把门控说成永远不丢失/不爆炸的保证。

下一组来源发现：固定2.8的RNN/LSTM/GRU官方页面均已打开。RNN正文已读，单层公式、tanh/ReLU、stacked输入、batch_first只改变输入输出而非hidden状态、层间dropout仅非最后层、output/h_n形状；未复制文档代码。文档中“previous layer at t-1”的散文易混淆，实际递推是同一层上一时刻状态，堆叠层另外接收上一层当前时刻输出。
- https://docs.pytorch.org/docs/2.8/generated/torch.nn.RNN.html
- https://docs.pytorch.org/docs/2.8/generated/torch.nn.LSTM.html （公式正文尚未核读）
- https://docs.pytorch.org/docs/2.8/generated/torch.nn.GRU.html （公式正文尚未核读，注意reset放在矩阵乘法内外的不同约定）
- https://arxiv.org/abs/1406.1078 ：只发现Cho等RNN Encoder–Decoder论文地址，原GRU定义/版本仍需读取。原始1997 LSTM和后续遗忘门的来源仍待核对，不从现代接口倒推历史结构。

2026-09-06：第十一组完成，全站294主题/588正文、559来源，第6批44/50。下一组建议一次完成本批剩余六篇bidirectional-rnn、neural-network-debugging、learning-curves、sgd、momentum、nesterov，减少重复构建和协调开销。需保留内容深度，不用复述旧文章凑数：双向处理与未来信息边界；真实故障定位；有重复划分/不确定性的学习曲线；SGD实际随机更新与采样假设；动量状态/符号约定；Nesterov前瞻梯度与框架重参数化。先核对具体来源。发布统计从实际正文生成；六篇全过才计六篇，不能提前完成本批。
