# 构建修正：旧本地搜索碎片已清理，正文与当前搜索fragment保全

在保存892cf6c原静态包后发现本地旧Pagefind输出积累，修正package构建管线并新增prepare-pagefind.mjs及3项Node测试/CI步骤。输出9,046文件246,917,236字节降为1,193文件13,151,301字节；1,518非搜索文件、1,000当前文章fragment逐字节不变。元数据散列相等额外断言未通过，原因未冒称确认；改以实际fragment保全及页面搜索验证判断，原失败/诊断保留。最终证据见editorial/corrections/010ac-search-output/validation.json及docs/research/010-search-artifact-cleanup.md。CI配额问题独立存在，没有删产物/测试或把旧CI改为成功。

---

# 续做状态：第10批测试全过，远端产物存储配额失败；新增信息抽取原型

2026-09-12。准确main892cf6c的CI34727351687已终态failure，禁止再轮询：check作业的全部检查/构建/浏览器步骤成功，最后upload-artifact报Artifact storage quota has been hit；prolog成功。原始终态和失败日志在pending-010/ci-010ac-terminal-failure.json及ci-010ac-artifact-quota.txt。不要写成整体CI成功，不删除旧产物或盲目重跑17分钟作业。当前内容工作可继续，远端存储交付另待恢复。

39fc065已私有备份两题四稿，41项MDX检查/真实schema/MDX/别名/套话扫描有效；正文与报告未改。新增preflight-011a/information_extraction.py与14项检查，程序需要明确实体表，保留原文偏移、否定/可能/引述来源和冲突证据；完整记录F1=10/11，抹上下文的对照4/11，仅七虚构文档。首轮把If A误当实体的失败及原件在ie-first-failure，修正说明information-extraction-review.md。输出/输入SHA在information-extraction-validation.json。没有此题MDX，其他三题还需实现。

下一步按下方六题组继续信息抽取、关系抽取、情感分析与文本分类的方法/原型/双语正文；已写两题不重复生成。全部正式数量500/1,000不变，生产旧内容和来源均保全。新静态产物包需绑定892cf6c最终构建；不把临时远端artifact当永久备份。

---

# 第11批：两题四稿与41项MDX检查，其余四题继续

2026-09-12；生产保全基线892cf6c175b8dc96c25b84ae6d4d31860a2c4193。第10批已500主题/1,000正文，main和工作分支私有备份已确认；准确CI34727351687终态若已到达见pending-010/ci-010ac-terminal-*.json，否则沿用同一运行，不查询旧0756352的CI。

semantic-role-labeling与coreference各两篇完整drafts-011a正文，八/九组对应公式、四解释练习、完整114/125行程序、两/三来源；20+21项直接MDX及真实schema/KaTeX/别名/文案扫描通过。当前证据见drafts-011a/README.md。preflight-011a两原创程序29项独立检查，分别用区间集合枚举和先行词森林/匹配排列核算；不冒充全文语言模型、语料性能或人工同行审校。没有此批图、冻结或正式登记。

SRL给定谓词/候选，约束区间不重叠和指定核心角色至多一次；角色编号取决于框架，不是通用语义。共指固定有序提及，零dummy与金标先行词集合边缘化；MAP森林与MAP分组不同，MUC/B³/CEAF保留缺失/额外提及并声明单例/零分母政策。评分器复核Pradhan2014的示例已标出处，不称原创语料。

接续六题组其余information-extraction/relation-extraction/sentiment-analysis/text-classification：source-evidence-011a.md已补有限方法读取，source-downloads-011a.json九原PDF缓存可复用。SemEval2014方面情感只有落地页元数据，PDF未读；IR教材只读第13章入口，需NB与评测子节；NLTK只读§1/1.1架构。AAAI事件模型页面403，未取得正文。先把所需方法核齐并写独立原型，再写双语稿；不重做已读来源。固定作者coref仓库3dd0a37，仅读调用和打分/损失，未执行上游。

预览4323已恢复，最近核PID72316/cwd本仓库/新路由200；后续先核服务再用。4324有其他服务，测试用确认空闲的4325；不杀无关进程，不新增用户标签。全目标仍缺500题/1,000正式正文、200实质导读及配套深化；这两题草稿不计出版数量。
