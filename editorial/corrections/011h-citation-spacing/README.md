# 英文引用前的空格修正

2026-09-13，speech-recognition、hmm-speech、ctc、rnnt、whisper五篇英文在句末标点后紧贴引用，实际手机截图可见“merged.The…”等阅读问题。修正只在非frontmatter、非代码段的`.`、`!`、`?`之后、引用式链接之前插入空格。中文、公式、程序、题目、答案、来源、版本1和主题数量不变。

保全：before/含五篇原正文与五个原正式测试，before-review-objects.json保留原五审校对象，原六类冻结payload和sha256.json完全不变。首轮111候选、3092算法、类型/构建和5条E2E均保留在pending-011/publication-evidence-011h-before-spacing；旧quality/preservation记录也在本目录。初轮E2E通过不意味着文案没有可修问题。

流程：correct-speech-citation-spacing-011h.py先在隔离目录组织修正候选，运行111正式程序/图测试、真实schema、MDX/KaTeX、literal AST、文案扫描和全量内容验证，全部通过再应用。record.json保存提案，applied.json保存实际应用和前后SHA。修正脚本已应用，不能重跑。修后的正式测试既检查原冻结文件，又明确校验这个限定空白变换及当前SHA；未覆盖冻结测试、重写数字或只刷新哈希。

最终版在publication-evidence-011h-final重新构建、链接和页面检查；初轮类型/Vitest记录仍只对应原执行范围，局部修正未改变类型、组件或实验代码，新增MDX由真实schema/编译再次核对。图资源未变化，不重新声称绘制或独立图审查。最终审校quality-review-011h-final.json明确引用本修正。
