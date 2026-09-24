# 015a：四种DQN扩展出版验收

2026-09-23；事实截点2026-09-04。新增四题八篇、25公式对、16解释习题对、四原创程序、16SVG、六有范围Source。累计704题/1408正文、1547Sources、627Python+1Prolog，第15批4/50。

## 内容与来源

Double DQN分开动作选择与评价：精确噪声枚举揭示高估及双估计低估，真实四状态控制保留八种子四成功四失败，两方法平均回报同为0.4645。Dueling逐步推导均值中心化和共享反传，说明V为Q算术均值、raw优势仍有平移自由度；九目标拟合不冒充RL速度。优先回放把原始优先级、概率、IS权重分开，核固定缓存均匀梯度与最大归一化缩放、树半开边界和重复/覆盖协议。回报分布用五原子投影展示均值、方差、端点质量和支持截断，不冒充参数后验或完整C51智能体。

[研究](../../editorial/pending-015/source-evidence-015a.md)、[原型](../../editorial/pending-015/prototype-review-015a.md)、[逐题双语自查](../../editorial/pending-015/manuscript-review-015a.md)说明实际范围。Double Q2010、Double DQN2015v3、Dueling2016、PER2016v4、Categorical2017和Rainbow2017v1分别登记；理论前提、版本时间、实际核读与未核成绩表/证明分开。固定Dopamine提交只读指定README/许可段及完整sum-tree，不复制或执行上游。所有审校均为单AI作者自查，非独立人工评审。

## 验证范围

42原型、58实际MDX、14图形、72联合及80正式候选检查有重叠，不把它们相加作为独立覆盖。八项隔离检查通过后冻结24payload；42候选文件与生产字节一致。全量6141算法、60Vitest、179类型文件及2KaTeX守卫通过；构建索引1408正文，链接/公式检查覆盖1478HTML和6124显示公式。

四条双语E2E核身份、公式、来源、别名与正文搜索、同题语言切换、先修跳转、键盘锚点、知识检查、代码复制回调及390/768/1536布局。12张最终页面截图实际查看，隔离图24当前场景与8张选定截图已核。Browser plugin not available，沿用仓库Playwright与已安装Chrome；现有开发预览4323，最终静态检查4325。复制回调使用替身；本次未重测共享收藏/进度或其他浏览器，这些检查也不替代整版验收。

原型先前失败日志和数值边界修正完整保留；正文的随机选表措辞、激活/投影工作空间与支持选择习题补充均有前版。Dueling图明确拟合Q并扩大颜色范围以容纳实际略大于4的预测；PER表明确为抽样概率。两组未变图保留实际看过的初次捕获，两组改图使用新捕获，不凭SVG相等推断PNG身份。八处图文插入可逆，冻结后正文未改。[最终记录](../../editorial/pending-015/publication-validation-015a.json)、[质量表](../../editorial/pending-015/quality-review-015a.json)、[保全](../../editorial/pending-015/preservation-015a-publication.json)绑定证据。

私有备份和准确SHA的CI状态另核；分支没有运行记录不算CI成功。仍缺296题/592正文、200实质论文导读及配套深化/整版验收。下一组六题为policy-gradients、reinforce、actor-critic、advantage-estimation、trpo、ppo，见[问题规划](../../editorial/pending-015/intake-015b.md)；尚未宣称已研究或成稿。
