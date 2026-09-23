# 014d 研究与原型记录

2026-09-23，基线0a7e9f902d0fda71aa6332aa6a54714f56e38522，单AI作者；五题尚未出版。生产生成报告仍667主题/1334正文。默认单代理，停止线为任一已知Codex账户窗口剩余≤20%保存并暂停；本轮开头周余94%，五小时未知。

## 来源核读：下载和阅读分别记录

下载/文本SHA见pdf-downloads-014d.json、fallback及mmr报告。CEUR LightFM链接未返回有界PDF，保留失败记录；改取作者论文arXiv v1，实际页面标记2015-07-30，不将两版本混称。原PDF、提取文本和来源页图片仅留临时研究缓存，不把无许可源文件提交私有仓库。

|来源|实际已读范围|借鉴点及边界|
|---|---|---|
|Yi等2019，Sampling-Bias-Corrected Neural Modeling for Large Corpus Item Recommendations|PDF1前800字符确认身份；2整页文本；3初次前4300字符后另完整重读；实看3页|双塔独立特征编码/点积、全目录softmax、批内负例与log采样概率修正。没有读完频率sketch算法或复现YouTube实验。作者使用PDF中的Aditee Kumthekar拼法。|
|Kang/McAuley 2018，Self-Attentive Sequential Recommendation|首页开头8个非空行；PDF3—4完整文本|移位目标、左补齐/截断、位置嵌入、因果mask、逐点FFN、残差/层归一、共享输出嵌入。不是全论文阅读，未复现SASRec训练。|
|Rendle等2009，BPR|首页8行身份；PDF3—4文本，第3页输出曾截断开头部分但训练集合/假设及第4页完整显示；实看4页|正观察对未观察的成对假设、未观察不是明确负例、独立性假设、log-sigmoid及正则。未执行LearnBPR或复现成绩。|
|Rendle/Freudenthaler/Schmidt-Thieme 2010，FPMC|首页8行身份；PDF3—4完整文本|普通有限阶链、购物篮与单下一项不同、篮项边际转移非行归一、全参数稀疏性。教学代码做单下一项平滑后缀模型，不冒充FPMC因子训练。|
|Kula2015，Metadata Embeddings for User and Item Cold-start Recommendations v1|PDF1前1200字符含版本日期；PDF2整页文本及图像|属性向量求和、用户/物品两种冷启动、已知属性假设、身份指示退化MF。代码为明确披露的线性交叉岭基线，不称LightFM复现。|
|Burges2010，From RankNet to LambdaRank to LambdaMART: An Overview|PDF1前8行身份；PDF2—3全文本，实看3页|同查询内成对比较、sigmoid/交叉熵、分数差梯度与并列。复用既有Source原值；新增读取范围另记，不替换旧note。不把局部一阶下降式声称成任意学习率保证。|
|Carbonell/Goldstein1998，The Use of MMR, Diversity-Based Reranking for Reordering Documents and Producing Summaries|PDF1整页文本与图像|身份、去冗余思想、lambda端点文字。印刷公式的外层括号使权重含义与端点文字冲突，不能无说明照录。该版本暂只作版本核验线索。|
|Goldstein/Carbonell1998，Summarization: (1) Using MMR for Diversity-Based Reranking and (2) Evaluating Summaries|首页10个非空行确认身份；PDF2公式及上下定义文本，另实看2页全图|确认lambda*Sim1−(1−lambda)*max Sim2；两相似函数可不同。正文以此明确版本为公式来源，不复现其五人研究。|
|Ziegler/McNee/Konstan/Lausen2005，Improving Recommendation Lists Through Topic Diversification|首页8行身份；PDF3—4整页文本，实看3页|ILS原式是无序对相似度之和（有序双和/2），不是均值；置换不变、分类体系、以秩融合的重排不同于MMR。本文平均量须明说再除以对数，不借用作者实验结果。|

六张首批来源页和补充TIPSTER第2页，共七张已经实际查看。SASRec/FPMC未查看页面图像，只读文本；图注扫描不是图像检查。程序精确实现与来源家族分工必须在正文说明。

复用Source快照位于research-inputs-014d/existing-sources.json。DPR已核物理PDF3—4图及5页片段、Pazzani已核记录的章节文本，可用于支持独立编码和内容属性；保留原对象。Koren/Hu/工作流来源只是备用，不因缓存计入新核读。

## GitHub参照

固定截点前提交与README/LICENSE哈希见github-sources-014d.json。三仓库均公开、只读下载：tensorflow/recommenders@48aba88b43501a6f0104b21cb99e24bb71ac5514，kang205/SASRec@e3738967fddab206d6eeb4fda433e7a7034dd8b1，lyst/lightfm@0c9c31e027b976beab2385e268b58010fff46096。

实际读README前80行中筛选的开头/检索/排序/冷启动/序列/特征行，每行最多220字符：TF入口8—15行及API代码相关注释/调用行；SASRec身份5行、旧环境9行、数据15行片段、运行命令52/58行；LightFM14/16行片段及教程/引文行。每份LICENSE只读前8行的Apache2.0标识，不称完整许可审计。不执行上游代码、不复制数据/图/实现。RecBole和上批项目已有缓存，未假称本组重读。

## 原创程序与实验边界

- towers.py：两座tanh塔共同训练，精确全目录softmax；训练命中率1只展示拟合，不是泛化。验证缓存等价、更新物品后重编码、资格过滤。重要性权重例子的期望为7，不把无偏配分函数估计等同无偏log损失或论文完整logQ算法。
- sequential.py：30合成会话/66训练转移，0/1/2阶稀疏后缀计数与正平滑，未见后缀逐级回退；8另列测试目标来自同样构造模式，非真实时序基准、非SASRec或FPMC训练。
- ranking.py：同一线性打分器拟合点式平方误差、严格偏好对logistic、归一化增益目标的列表CE。后者是明示的教学选择，不命名为完整ListNet。报告训练NDCG，不能将训练比较当泛化或混用三损失的绝对值。
- cold.py：训练27对，留出37对按暖/暖9、新用户/暖12、暖/新物品12、双新4分组；身份基线与属性交叉岭模型。真值由属性交叉生成，是有利合成条件；元数据假设提前已可用。首次demo因np.int64无法JSON输出失败，原件与重现日志保存在initial-cold；只转换输出ID为内建int，增加序列化回归。
- diversity.py：MMR逐步选取、relevance过滤与候选约束、原始对和/平均相似/平均不相似/类别覆盖。lambda=0也以相关性最高者起步，明示tie规则。lambda降低可选入低相关新类别；不能用一个多样性数值宣称用户满意。

41项原型检查通过（tests-initial.txt）：两塔逐参数有限差分、三排序目标有限差分、缓存标量点积、岭正规方程、留出值改动不影响训练、后缀平滑手算、跨会话边界、MMR逐步手算/负相似/空预算、指标不定义的边界、冷启动四区间及修复序列化。未写完整正文、图、正式候选或生产页面；不能提升出版计数。
