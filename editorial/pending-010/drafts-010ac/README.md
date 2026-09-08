# 当前：五题十篇完整稿，114项MDX检查，20张独立计算图

2026-09-08。contextual-embeddings 已写完整双语正文，新增10组显示公式、完整154参数演示/55参数差分说明、四解释习题与三项限定来源。该题25项直接MDX检查通过；共享检查器扩展后，其余四题重新检查24/26/21/18项，共114，无跳过。五题总计42组对应公式。

当前报告：上下文题使用 validation.json、schema.json、syntax-editorial.json；其他四题的程序/结构报告改用 validation-all-five.json，其原schema与syntax-editorial绑定正文/配置未变，继续有效。旧validation、validation-current等报告保留历史检查器指纹，不当成当前报告。五题正文都还未插图、冻结或生产登记，状态written。

20张图和五份不可静默覆盖的data.json在public/examples/nlp对应五题目录；图由真实MDX执行，9项数值/几何检查、三宽四字体30组Chrome检查通过。已目视五英文手机/五中文桌面图，并修正嵌套依存弧的假交叉；详见[图与实际证据](../figures-010ac/README.md)。保留原坏图、浮点求根误判和修复，不把原先文字边界检查通过当成图形语义正确。

下一步把已验收图以figure/picture和双语说明插入草稿；更新受影响报告，再准备正式路径测试和真实元数据集成演练，通过后才冻结/登记。完整页面、最终构建搜索、学习控件和正式新提交CI尚未验证。正式495/990、第10批45/50不变。

---

以下为前次稿件状态。

# 当前稿件：四题八篇完整双语稿，89 项正文检查

2026-09-08。part-of-speech、named-entity-recognition、constituency-parsing、dependency-parsing 均有完整双语正文、程序、metadata、四解释习题；显示公式分别9、8、9、6组，共32组。状态均为 written，无图、冻结或生产登记。contextual-embeddings 仍只有原型和研究，下一步写完整双语稿。

当前正文检查：POS24、NER26、成分21、依存18，全部通过，无跳过。POS 使用 `part-of-speech/validation-current.json` 接续原 validation.json；其源码/正文未变，因共享检查器拆出专属测试、增加三题数字核对及显式通过/跳过计数而重跑。原报告继续保留历史输入，不能当成绑定新检查器的报告。其他三题各自 `validation.json`、`schema.json`、`syntax-editorial.json` 对应当前内容；POS 原 schema 与 syntax-editorial 绑定文件未变，继续有效。

本轮两语逐节 AI 作者核读，并用直接 MDX 程序检查数字、练习和模型边界：NER保留BIO2/IOB1/IOBES差异、45参数差分范围和精确跨度；成分保留CNF限制、最佳树/总质量/计数及不终止反例；依存明确包含自身的后代子树连续性、单根孩子、投射限制和独立提供的关系标签。不是独立人工同行审校。初稿登记使用不存在的动态规划/概率编程简称，在运行检查前改为真实目录ID；未冻结原稿没有被用于生产。

[NER计数纠错](../../corrections/010ac-crf-parameter-count/README.md)保留旧说明、精确diff与实际数组计数。程序和原型测试均未改。下一步：上下文词表示全文、整组计算图、真实登记集成/正式路径演练、冻结、页面和搜索验收。旧出版脚本不能重跑。

---

以下为301a9b1时的历史稿件记录，当前状态以本页顶部为准。

# 010ac 双语稿件

当前仅 part-of-speech 两篇完整 MDX 已写，保持 `written`，未出版。其余 contextual-embeddings、named-entity-recognition、dependency-parsing、constituency-parsing 的程序和研究在相邻 preflight 目录，正文尚未开始。

词性标注以同一 `fish` 在不同句子中的语法作用开场，讲清标签规范、词频多数基线、带 EOS 的一阶 HMM、加性估计、Viterbi、前后向、UNK 词表与准确率。两语包含相同完整程序、9 组显示公式、手算表和四组解释练习；不把教学模型当成 TnT 复现，不把玩具查询成绩当真实测试准确率。

当前有效报告：

- `part-of-speech/validation.json`：24 项通过，直接执行英语 MDX 的程序，中文代码逐字对应；18 项原型检查加结构、输出和正文额外数学检查。新反例独立验证逐位置后验最优可能拼成零概率路径。
- `part-of-speech/schema.json`：两稿符合真实生产 schema。
- `part-of-speech/syntax-editorial.json`：两稿 MDX/KaTeX 编译、实际元数据别名检查和限定到本目录的现有文案扫描通过；记录真实命令/输出/输入 SHA。扫描不替代逐段编辑。

本轮逐节 AI 作者核读两语定义、边界、推导、数字、代码范围、练习与来源映射。英文完整保留中文的论证与限制，没有缩写成摘要。核读发现 Source 类型没有独立 license 字段，在未冻结 metadata 中移除该额外字段；固定根许可证的证据仍在研究与下载清单中。schema 报告只针对文章 frontmatter，不能被说成已验证 Source 接口全部字段。

仍需：余四题全文、逐题计算图、正式路径演练、元数据完整集成检查、最终渲染/浏览器核读、冻结、生产登记与准确提交 CI。`scripts/check-structured-nlp-drafts.py` 只对显式主题路径检查，缺失稿件会失败，不回退旧正文。后续改变该检查器后，应按实际依赖差异说明旧报告的历史范围，不能只刷新指纹。
