# 011a：六题十二篇完整稿，118项MDX检查通过

2026-09-12。六题semantic-role-labeling、coreference、information-extraction、relation-extraction、sentiment-analysis、text-classification均已写完整双语正文，共37组对应显示公式、24道解释练习、六个完整原创程序，13个去重限定来源对象。Pang2002对象在两题间复用且字段完全相同，不能重复登记。状态written；没有本组图、冻结或正式登记，正式仍500主题/1,000正文。

当前证据：all-six-validation.json；各题validation-all-six.json，唯情感分析使用validation-all-six-corrected.json。每题检查20/21/20/19/19/19项，合计118，无跳过。schema-all-six.json、mdx-all-six.txt、aliases-all-six.txt及prose-all-six.json覆盖最终12稿和6实际元数据。旧两题/三题报告保留，但共享检查器已扩展，不能冒充当前报告。

情感分析首轮发现正文把尚未出版的precision-recall指向wiki路径；现改为两语目录入口，保留原失败日志与unpublished-link-correction.patch。没有修改公式、代码或原型来让检查通过。三个新概念稿说明各自简化：关系分类器不是Mintz远程标注或官方SemEval评分器；情感规则保留讽刺/not only失败；工单NB保留组划分、验证选择、OOV和拒答分母。

preflight-011a/validation-six-programs.json与tests-six-programs.txt是六程序当前82项独立测试；旧29项和IE14项报告保留其历史范围。下一步制作六题真实计算图并验证三宽四字体，然后插图、重新核对受影响输入，按正式路径演练再冻结。不要先计出版或重跑旧发布器。

---

# 011a双语草稿：当前两题

2026-09-12。semantic-role-labeling与coreference已写四篇完整正文，共17组对应显示公式、每题四道解释练习及完整程序，来源分别2项和3项。状态written；没有计算图、冻结或正式登记，正式仍500主题/1,000正文。

- SRL：20项直接MDX检查，含14独立原型、4结构/输出及2正文数字/习题；八组公式。
- 共指：21项直接MDX检查，含15独立原型、4结构/输出及2正文数字/习题；九组公式。
- 两题各自validation.json、tests.txt及schema.json绑定当前输入。scripts/check-language-task-drafts.py实际执行英文MDX并检查中文程序、公式与引用相同，真实目录和先修链接有效；无原型fallback。
- 四稿MDX/KaTeX和两份实际metadata别名检查成功；原生工具命令输出及SHA补存在editorial-validation.json。prose-validation.json复用生产固定套话规则，仅作提示，不冒充人工审校。

下一步其余四题信息抽取、关系抽取、情感分析、文本分类的方法/原型/双语正文，然后成组制作真实计算图及正式候选验收。已有两题暂不重复冻结；不运行旧出版器。来源限定读取与未读范围见../source-evidence-011a.md。
