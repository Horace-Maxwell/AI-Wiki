# 接续：NER、成分与依存三题六篇完整草稿

2026-09-08。本轮写成 named-entity-recognition、constituency-parsing、dependency-parsing 三题完整双语正文，新增23组对应公式、各自完整原创程序、每题四组解释习题，以及7项限定来源。三题直接MDX检查26+21+18=65项；连同使用当前检查器重新检查的词性标注24项，共89项通过。六篇新稿真实schema、MDX/KaTeX、别名和限定文案扫描通过。

[当前稿件与报告](../../editorial/pending-010/drafts-010ac/README.md)列出有效路径和旧报告范围；[新增核读](../../editorial/pending-010/source-evidence-010ac.md)说明Penn Treebank方法、Collins MLE和McDonald2005的具体读取位置。检查中纠正旧说明的NER参数数50→45，保留[原件、计算与diff](../../editorial/corrections/010ac-crf-parameter-count/README.md)，程序及旧测试不改。

目前五题中四题已有完整双语稿，尚缺contextual-embeddings正文，全组无图、冻结或正式登记。正式仍495主题/990篇，完整目标仍缺505题/1010篇、200实质导读及配套深化。下一步完成上下文词表示，再集中做图和正式候选/渲染验收；本次未改生产内容，不重建网站。

---

以下为上一轮研究与原型记录。

# 第 10 批最后五题：研究与可运行原型

2026-09-08。对应 contextual-embeddings、part-of-speech、named-entity-recognition、dependency-parsing、constituency-parsing。

五个原创 NumPy 程序及 86 项检查已保存；包括 HMM/CRF 序列推断、PCFG/依存解析和带完整梯度的双向语言模型。手算分数、独立枚举、有限差分、无可行解和数值边界均有实际检查。[程序与运行入口](../../editorial/pending-010/preflight-010ac/README.md) 说明模型范围；[验证报告](../../editorial/pending-010/preflight-010ac/validation.json) 绑定最终输入与输出。

[来源证据](../../editorial/pending-010/source-evidence-010ac.md) 记录八份论文/讲义的不同阅读深度，以及三个固定 GitHub 提交的具体代码范围。只读过的章节可支持后续主张；Penn Treebank 仍只是发现线索。ELMo、TnT、神经 NER、Eisner 与 PCFG 的五张指定 PDF 页此前实际查看以核对公式与 OCR；原作者程序未运行、原材料未再分发。

本轮随后写成 part-of-speech 的完整双语稿，包含 9 组对应显示公式、完整程序与四组解释习题；24 项检查直接执行 MDX 代码，真实 schema、MDX/KaTeX、别名及现有文案模式检查通过。详见 [稿件索引](../../editorial/pending-010/drafts-010ac/README.md)。其余四题仍待正文，全组均未制作计算图、冻结或正式登记。正式出版仍为 495 主题/990 正文，第 10 批 45/50；整版仍缺 505 主题、1010 正文、200 实质论文导读及配套深化。下一步补齐四题全文，再按 D007/D008 演练正式候选并冻结。

上一出版提交 0756352cbebe7129ee8c50622172622ecae8e649 对应 CI 34237840484 已终态成功，check/prolog 两项成功；原始终态结果保存在 [CI 证据](../../editorial/pending-010/ci-010ab-terminal-success.json)，无需重复轮询。这不替代下一次生产变更的 CI。
