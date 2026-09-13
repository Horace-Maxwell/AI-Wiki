# 011a双语草稿：当前两题

2026-09-12。semantic-role-labeling与coreference已写四篇完整正文，共17组对应显示公式、每题四道解释练习及完整程序，来源分别2项和3项。状态written；没有计算图、冻结或正式登记，正式仍500主题/1,000正文。

- SRL：20项直接MDX检查，含14独立原型、4结构/输出及2正文数字/习题；八组公式。
- 共指：21项直接MDX检查，含15独立原型、4结构/输出及2正文数字/习题；九组公式。
- 两题各自validation.json、tests.txt及schema.json绑定当前输入。scripts/check-language-task-drafts.py实际执行英文MDX并检查中文程序、公式与引用相同，真实目录和先修链接有效；无原型fallback。
- 四稿MDX/KaTeX和两份实际metadata别名检查成功；原生工具命令输出及SHA补存在editorial-validation.json。prose-validation.json复用生产固定套话规则，仅作提示，不冒充人工审校。

下一步其余四题信息抽取、关系抽取、情感分析、文本分类的方法/原型/双语正文，然后成组制作真实计算图及正式候选验收。已有两题暂不重复冻结；不运行旧出版器。来源限定读取与未读范围见../source-evidence-011a.md。
