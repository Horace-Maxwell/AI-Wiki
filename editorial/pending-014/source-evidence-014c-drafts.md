# 014c 推荐基础六题：正文与来源检查

2026-09-23；单AI作者核读、编写与自查，不是人工或独立同行评审。基线c9c3605c72f88017f76f326dadcc448d49d90ec9。六题十二完整草稿，尚无生产出版、冻结或图文联合验收；计数仍661主题/1322正文。

## 已读来源与边界

缓存身份、URL、哈希见`pdf-downloads-014c.json`，下载不等于阅读。物理PDF页码优先于可能冲突的期刊排印页码。以下是实际已读范围，不声称全文：

|来源|实际读取|支持的论点/未复现内容|
|---|---|---|
|Koren/Bell/Volinsky 2009，Matrix Factorization Techniques for Recommender Systems|第1页开头9个非空行；2—4页完整布局文本，实看4页图像|内容/协同、邻域/潜因子、仅观察项、偏置、SGD/ALS；不复现Netflix或准确率。大学PDF经CMU课程入口发现。|
|Hu/Koren/Volinsky 2008，Collaborative Filtering for Implicit Feedback Datasets|第1页身份；2、4页文本，3页末5500字符，实看4页|偏好与置信、全对损失、Gram分解与ALS；不复现数据/基准。|
|Sarwar等2001，Item-Based Collaborative Filtering Recommendation Algorithms|提取文本乱码，实际看1、4、5页图像|身份、共同评分调整余弦、绝对权重分母预测、邻域预计算；正邻居/收缩是本例选择，不归为论文原算法。|
|Pazzani/Billsus 2007，Content-based Recommendation Systems|第1页身份；2—3、5—7、10—12、16页文本|属性、画像、线性回归、Rocchio及表示限制；未实看章节插图，不采纳显式标签无噪声的一般性断言。|
|Rendle 2010，Factorization Machines|第1页身份，2—3页文本；实看3页图像|二阶式、平方展开恒等式、导数、损失可替换；不复现成绩。|
|Rendle，libFM 1.4.2 Manual|第1页标题/2014-09-14日期；3、7页文本|稳定稀疏索引、训练/初始化选项；未执行上游软件。|

GitHub固定截点前提交与文件哈希见`github-sources-014c.json`。recommenders-team/recommenders核读README33—43行，支持数据/模型/评估/选择/上线的工作划分；benfred/implicit核读9—27行，提供ALS/BPR/逻辑MF及检索实现方向。RecBole与libFM只核读首90行中筛出的介绍/标题，不等于实现审计。四个LICENSE均只读开头8行：前三MIT，libFM为GPLv3标识；没有把片段阅读写成全文许可审计。没有复制上游代码/图/正文或执行脚本；本组只新增链接来源对象。

## 主题—来源—独立教学问题

|主题|来源|原创机制与检查|
|---|---|---|
|recommendation-systems|Koren、Pazzani、固定Recommenders README|时间可用性、资格/候选/排序、候选召回上限；20过去/12未来，物品1合法2次/泄漏14次；规则不是训练模型。|
|collaborative-filtering|Sarwar、Koren|共同评分调整余弦；支持收缩和正邻居为明示变体；独立标量循环、凸组合界限、缺失与零不同。|
|matrix-factorization-recsys|Koren、Hu|全局每参数一次惩罚、固定均值、真实偏置/因子ALS；正规方程、旋转、164/88合成留出；不以随机留出冒充时序评估。|
|implicit-feedback|Hu、Koren|全对加权ALS与共享Gram；稠密方程独立比对、未观察损失5.2、置信手算1/2和5/6、零用户。|
|content-based-recommendation|Pazzani、Koren|单位化属性+带不惩罚截距的岭画像；同元数据不可区分、贡献和、概率反例、新物品≠新用户。|
|factorization-machines|Rendle、libFM手册|二阶FM真实梯度训练；显式对枚举、逐参数有限差分、零因子停滞、双独热特例；32/8合成留出不证明行业性能。|

## 数学、双语与文案自查

逐篇对照两语言六节：相同定义/假设、32对逐字公式、完整相同代码、数值、简化、来源及24组问答。正文先从可判断的情形进入；不同文章分别承担流程/邻域/显式因子/隐式加权/内容画像/特征交互，没有通过换标题重复计数。复杂度区分稀疏理论与本程序稠密扫描/日志真实成本。内容画像的线性贡献不是因果；FM分数不是点击概率；冷启动没有伪装已解决。文案按仓库STYLE手工检查并跑生产模式扫描，不声称人工写作或检测规避。

## 检查与保全

- 原型初测45项通过，见preflight-014c/tests-initial.txt。代码复核发现implicit.solve_rows与fm.objective_gradient直接接收列表时没有在后续矩阵操作前转换；原件存initial-api，修复并加两项输入等价测试，47项通过。既有demo数值未因此改变。
- 首次实际MDX71项通过；随后literal检查发现概览裸集合花括号被解释为JS表达式。保存literal-set原稿，改成行内代码。第一次替换范围过宽改到代码块，实际MDX立即报SyntaxError；错误输入与报告保存在overbroad-set-escape。随后仅从已测原型恢复代码块，正文集合保留字面样式。没有改动生产正文或冻结稿。
- 最终draft-validation-014c-reviewed.json：71项，12正文、32公式对、24练习对、7来源。schema/prose各12/12；MDX+KaTeX十二篇、literal十二篇、六份别名元数据通过。最终报告逐文件绑定SHA；失败报告只保留历史，不当作当前通过证据。
- 图示、响应式实看、正式候选、冻结、完整生产回归、私有备份仍待完成。不能晋升出版数量。
