# 012f：六题图文与正式候选

2026-09-20，单AI作者延续已记录的限定来源、逐节双语审读和独立计算。原稿研究及正文审读见source-evidence-012f.md与source-evidence-012f-drafts.md；这两份是原阶段记录，不能代替当前文件哈希。

24张原创SVG从实际MDX的六个程序取值，包含八张4×4真实像素格、CLIP候选概率、融合方差、VLM信息上界、编辑后验/离散误差、ControlNet门控/抵消。13数值几何检查与36浏览器组合通过，实际查看六张英文桌面和六张中文手机最终图。四字体边界、真实图片选择与HTTP检查在figure-evidence-012f/report.json；没有把生成截图当作已经查看。

初次测试抽取的共享类被unittest当成具体测试类，产生setUpClass错误；保留失败后改为纯mixin，13具体检查通过，无跳过。英文图数字前空格修正保存完整旧renderer/data/SVG及初次浏览器证据。尝试按截图字节复用中文视觉结论发现字节不同，放弃复用，十二张最终图全部重新实看。

十二个figure块可精确移除以恢复原草稿；其余正文、公式、程序、例子和答案未改。79实际MDX检查+13图检查=92，schema/MDX/KaTeX/字面AST/文案通过。checkpoint-012f-integrated.json同时绑定新增通用computed_figure_checks.py，旧drafts检查点只适用于插图前。

104正式候选检查由55独立算法、36出版检查和13生产路径图检查组成；隔离目录/private/tmp/aiwiki-012f-formal-candidate执行，全部七项阶段命令通过后才冻结和应用。静态对象键、真实schema、MDX、字面AST、别名和全站内容登记均检查。stage-validation-012f.json绑定60候选文件及测试依赖，正式文件须与候选逐字一致。

来源去重18项，新增17项；generation-ldm-v2与已有Source对象精确相同而复用，拒绝覆盖或重复登记。各题六个冻结payload和哈希清单保留，review为AI技术检查。正文发布的最终类型、构建、链接、双语页面和搜索验收另记；此记录本身不宣称整版完成。
