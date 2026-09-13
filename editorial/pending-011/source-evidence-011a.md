# 011a：语言任务的限定研究记录

2026-09-12。原始PDF临时缓存路径和SHA见source-downloads-011a.json。下载不等于核读；下述范围外不作为已验证依据。原论文、树库或作者程序没有分发和执行。

## 已核读：语义角色标注

- Gildea与Jurafsky，2002，CL28(3):245–288，[原论文](https://aclanthology.org/J02-3001.pdf)。`pdftotext -layout`文本144–215行的角色/FrameNet定义，414–456的§4开头、短语类型和给定边界条件，727–788的位置、主动/被动、中心词及数据划分开头。752–788重新单独读取，补全首次合并输出截断的语态/中心词部分。没有核读§4.2完整估计、全部实验或完整历史；未将引言的历史归属当作一手历史事实。
- Palmer、Gildea、Kingsbury，2005，CL31(1):71–106，[PropBank原论文](https://aclanthology.org/J05-1004.pdf)。文本231–355，§3角色集/frameset/动词逐项角色和ArgM表；实际查看PDF物理第5页（印刷75），核角色编号并非跨谓词统一语义、Arg0/1只是一般倾向。未读完整注释细则、数据或训练实验。
- 原创教学程序固定一个谓词及候选连续区间，采用线性打分、非重叠及指定核心角色至多一次的动态规划。它不是上述论文估计器或完整PropBank约束实现；不处理断续、指称/延续角色和隐含论元。候选生成、词义选择、文本编码与真实语料训练均在范围外。

## 已核读：共指消解

- Lee、He、Lewis、Zettlemoyer，2017，[EMNLP原论文](https://aclanthology.org/D17-1018.pdf)。文本75–264的任务、三项打分、跨度表示、剪枝与潜在先行词边缘似然；75–108、214–239和242–264单独补读混栏/首次截断部分。实际查看PDF物理第2页（印刷189），核先行词必须更早、dummy为0和乘积归一化。跨度编码只作原方法说明，未实现或逐式核LSTM内部。表1尾部作为计分口径线索；不作本文复现性能或完整基准比较。
- Pradhan、Luo、Recasens、Hovy、Ng、Strube，2014，[评测参考论文](https://aclanthology.org/P14-2006.pdf)，ACL短文30–35。文本386–449、449–549及551–566，§4例子和MUC/B³/CEAF公式；分段补读避免合并输出截断。保留漏检e与多检h/i，不擅自向两边补齐提及；核MUC .4、B³召回35/84/精确.5、CEAF_e召回.65/精确1.3/3。这里只读OCR/排版文本，未视觉核图1或全文评测实验；自写小例匹配器不是官方CoNLL文件评分器。
- [作者GitHub模型](https://github.com/kentonl/e2e-coref/blob/3dd0a370e47b629c2cb6a6cfdfe722bfac985ce6/coref_model.py)，固定2017-09-18提交3dd0a370e47b629c2cb6a6cfdfe722bfac985ce6，文件SHA见coref-github-downloads.json。读167–226候选/剪枝调用/损失求和，248–302正确集合logsumexp、距离特征、配对网络、mask及零dummy。没有读/运行自定义coref_ops内部；不能把调用点当成验证过的边界实现。README前16行核论文身份和旧依赖；根LICENSE前6行仅确认Apache-2.0身份，不声称审计权重、数据和全部依赖许可。
- 原创程序在给定有序提及和数值分数上求先行词分布、边缘损失和梯度；完整训练仅拟合这些自由分数，不是文本编码器或提及检测器。加入MAP先行词森林不等于MAP聚类的独立枚举反例；小规模CEAF用精确位掩码匹配，大小明确限制。

## 仅缓存或发现，不能用于方法核验

M95-1005、P09-1113、P15-1034、S10-1006与Pang2002 PDF已缓存，尚未读其完整方法；MUC方法目前用Pradhan2014限定章节核验。其余四题信息抽取、关系抽取、情感分析、文本分类仍需补方法及第二来源。检索引擎给出的crawl/published字段不能替代论文出版日期。第11批尚无正式正文。

## 后续补读：关系抽取、信息抽取与文本分类

以下读取发生在上述“两题先行”之后，不改写早期发现记录。

- Mintz、Bills、Snow、Jurafsky，2009，[原论文P09-1113](https://aclanthology.org/P09-1113.pdf)。文本175–240：有向二元关系、§4远程监督及跨句同实体对特征聚合、多类逻辑回归、§5.1词汇特征。§7仅核开头441–449的留出知识库/人工评测区分；表格及其后段首次合并输出截断，不作完整评测核验。尤其不能把“实体对在知识库有关系”写成“任意共现句都证明关系”。
- Hendrickx等九位作者，2010，[S10-1006](https://aclanthology.org/S10-1006.pdf)。文本19–66的任务与九类关系开头，94–114的真实性/否定与模态排除边界，170–177的给定句子和两个标注名词项，检索精确显示147–152的方向性、忽略OTHER及官方九关系宏平均F1。未读完整九类定义或运行官方评分器；不能把19个有向标签直接宏平均就叫作官方计分。
- Angeli、Johnson Premkumar、Manning，2015，[P15-1034](https://aclanthology.org/P15-1034.pdf)，ACL-IJCNLP长文344–354，元数据已核作者/2015年7月。文本33–80的两阶段思路，33–65单独补读截断处；303–342的紧凑子句/三元组与fake gun不能删fake。尚未完整核读§3训练、自然逻辑算法或14种原子模式，未看图和运行系统。足以支持“提取时要保留改变语义的上下文”，不足以声称复现作者OpenIE。
- Pang、Lee、Vaithyanathan，2002，[作者PDF](https://www.cs.cornell.edu/home/llee/papers/sentiment.pdf)。文本116–149的电影评论、评分标签和人工词表基线；154–217的测试数据参与第三词表构造、词袋特征与朴素贝叶斯加一平滑。未完成§5.2/5.3或§6实验条件核读，不排名NB/ME/SVM。第三词表不能作为无泄漏的独立测试基线。
- Manning、Raghavan、Schütze，[IR教材第13章入口](https://nlp.stanford.edu/IR-book/html/htmledition/text-classification-and-naive-bayes-1.html)，页面版权2008、生成日期2009-04-07，访问2026-09-12。网页L3–28：分类/过滤、人工规则和监督标签；还未进入NB估计或评测子节。这是AAAI事件模型论文页面403后的另一份原作者教材来源；没有声称取得被拒页面的正文。
- Bird、Klein、Loper，[NLTK第7章](https://www.nltk.org/book/ch07.html)，访问2026-09-12。网页L0–55：限定关系到结构化记录，以及句子分割、词元化、POS、实体、关系的简单流水线。未读全章算法/数据/代码许可，不运行书中代码；保留为教学组织参考。
- [SemEval2014方面情感任务S14-2004](https://aclanthology.org/S14-2004/)仅落地页元数据：Pontiki、Galanis、Pavlopoulos、Papageorgiou、Androutsopoulos、Manandhar，2014年8月27–35页。PDF方法尚未读，不能据此宣称完成方面级任务研究。

## 方面情感与分类估计/评测补读

- Pontiki等六位作者，2014，[S14-2004原PDF](https://aclanthology.org/S14-2004.pdf)，新增缓存SHA在source-downloads-011a-absa.json。读文本68–120：SB1方面词抽取、SB2给定方面词的四极性（positive/negative/conflict/neutral）、SB3类别检测和SB4给定类别的极性；conflict对应同一方面同时出现正负意见，不是净分为0就当neutral。检索片段291–294核SB2/SB4用accuracy；未完整读数据集构造、全指标或排行榜。原型采用自定义局部规则，不是论文参赛系统或VADER。
- IR教材[朴素贝叶斯分类](https://nlp.stanford.edu/IR-book/html/htmledition/naive-bayes-text-classification-1.html)，网页L4–40：词表内词元、位置共享条件概率、重复词计数、对数计算、训练文档类先验和加一平滑。L40核B=词表大小及词分布先验/类先验区别；未读该页后的全部算例或完整理论推导。
- IR教材[文本分类评测](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-text-classification-1.html)，网页L3–22：单/多标签区别、不均衡类别、accuracy不足及macro/micro口径。L23–49仅显示历史表格，不用于本项目性能比较；不声称复现Reuters数据。两页都访问于2026-09-12，基于2008教材在线版。
- relation.py是自定义两关系族/五有向类别的监督词汇袋分类器，提供实体ID与区间，跨句特征求和；不实现Mintz的知识库对齐或官方SemEval九关系评分器。方向错误同时产生FP/FN，OTHER不参加族宏平均但其错分仍计数；新增20个正确OTHER只抬accuracy、不抬macro的反例已经计算。
- sentiment.py为给定单词方面表的局部词典/窗口基线，未实现完整目标抽取或学习分类器。词义组合和讽刺失败保留；加入否定规则在六例上accuracy不变但错误身份改变，不能声称单一规则必然提升系统。
- text_classification.py是自定义单标签合成工单流水线，训练集拟合词表/先验/词概率，验证集选择平滑参数，测试不参与选择；忽略OOV并报告已知词比例，可按说明阈值拒答。阈值0.7是教学设定而非经校准保证；模糊工单charge error的预期标签明确是此虚构例的意图，不是唯一语言解释。
