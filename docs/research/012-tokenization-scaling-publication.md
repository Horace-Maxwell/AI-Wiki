# 第12批末四题：分词与缩放验收

2026-09-20，单AI作者核读与技术检查。新增BPE、SentencePiece、Unigram分词、缩放定律四题八篇，26公式对、16组解释习题、8来源和16计算SVG。第12批达到50/50；全站600主题、1200正文、1420来源、523Python+1Prolog。不是完整版或独立人工专家审校；还缺400主题/800正文、200实质论文导读及配套深化与整版验收。

来源、逐节双语检查与图文候选证据分别见[source-evidence](../../editorial/pending-012/source-evidence-012j.md)、[正文审查](../../editorial/pending-012/source-evidence-012j-drafts.md)、[图文检查](../../editorial/pending-012/source-evidence-012j-integrated.md)。11张选定PDF页实际查看；固定作者仓库只读明确范围，不执行缓存源码。SentencePiece实际运行官方0.2.1 wheel，requirements已锁定，许可证/来源/安装哈希有记录。

27原型→43实际MDX→10图→53联合→61正式候选。隔离stage七类检查全过后冻结24payload；候选与生产精确一致。8张独立图和12张最终文章截图实际查看，24独立图浏览器组合通过。实际小计算包括aaa重叠、原文/正规化文本/未知ID、Unigram穷举/EM、合成缩放拟合/外推失败，不冒充语言模型基准。

最终检查：4,498算法测试、60Vitest、156文件Astro检查及2KaTeX版本守卫；1200篇中英Pagefind索引；1270HTML的内部链接、锚点和4866显示公式；4完整双语E2E（40.3秒）通过。流程覆盖来源、先修键盘跳转、题目、代码复制回调、同主题同锚点语言切换、双语别名与正文搜索、三尺寸图/公式/代码边界。书签和进度运行时代码未改，本轮不重复它们的浏览器流程。

实看发现行内代码连续空格在CSS中折叠，已做[一条样式纠错](../../editorial/corrections/012j-inline-code-whitespace/review.md)，并以真实DOM Range验证两个空格的显示宽度。正文、公式、程序及冻结稿都未改。最终types/build/links/e2e使用`publication-evidence-012j/*-final.txt`；早期同名无-final文件保留历史，不能替代最终页面证据。算法/内容/文案/Vitest在本轮确已运行且相关输入未变，明确复用。

`publication-validation-012j.json`与`preservation-012j-publication.json`绑定最终文件和保全结果；共享CSS仅允许明确一行变更，requirements仅追加官方固定版本。SentencePiece原生绑定退出时有DeprecationWarning，不影响测试，未隐藏警告。本机为Python3.12.4/macOS ARM64，未声称Linux已实测。

现有预览4323/PID21614属于本仓库，目录和八文章路由均HTTP200；没有新开标签。静态E2E独占4325并已退出。下一批[训练预算与数据](../../editorial/pending-013/NEXT.md)已做资料定位/缓存，尚未核读方法或写稿。私有备份的准确提交与CI状态在推送后另核；不拿另一提交的绿色结果替代。
