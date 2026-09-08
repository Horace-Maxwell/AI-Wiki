# 010aa图、候选登记及生产局部检查证据

三题各四图由scripts/render-text-feature-examples.py直接执行实际MDX生成，数值文件位于public/examples/nlp各题目录。默认读written稿，--production读生产稿；数据不一致则拒绝覆盖。七项图数据/几何/引用检查见tests/test_text_feature_figures.py，正式包装强制使用生产路径。

图首次Chrome启动被文件系统沙箱终止（SIGABRT/EPERM），日志sandbox-launch-failed.log保留。获准在沙箱外运行本机浏览器后，首轮完成18组合，只有平滑图英文UNK标题在monospace字体下越界；browser-first-failed.json保留。缩短标题，并补中文图说明及条目名称本地化后，browser-passed.json记录18组合全部通过。

隔离图目标流程：在健康4323预览的真实SVG资源上构造picture容器→切语言/390、768、1536宽度→currentSrc正确且非空→核四字体边界、全页宽度与运行错误。脚本check-text-feature-figures.mjs的AI_WIKI_FIGURE_REPORT_DIR必须是新路径，截图保存在临时目录；不能拿这个隔离流程替代正文页面验收。完整页面证据另见publication-validation-010aa.json和docs/research/010-text-features-publication.md。

添加图后的三份draft-validation和对应日志共77项检查通过，原先drafts-010aa中的报告保留，不能混用旧SHA。schema-validation和mdx-compilation核六篇带图稿。stage-formal-tests是登记前独立目录的90项正式测试，stage-schema核六篇候选；production-*.log是实际登记后的83文章+7图检查。所有记录保留实际范围，不把AI作者检查写作人工同行审校。
