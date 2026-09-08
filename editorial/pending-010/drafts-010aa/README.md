# 010aa：词袋、TF-IDF、语言模型平滑的完整双语待出版稿

2026-09-08。基线 `4132fa2f179e233775c5e81b37433384d5329b94`。这里保存三题六篇原创实质稿、三份主题元数据及本轮实际验证记录；仍为 `written`，**尚未冻结、出版或登记 checked**。正式计数仍为 489 个主题、978 篇正文，不能把本目录计入正式成果。

| 主题 | 双语对应显示公式 | 从 MDX 执行的检查 | 新增限定来源 |
|---|---:|---:|---:|
| bag-of-words | 6 | 25 | 2 |
| tf-idf | 6 | 25 | 5 |
| smoothing-language-models | 11 | 27 | 2 |

每题两种语言都有完整论证、假设、复杂度、同字节标准库程序、局限、四组解释习题和段落旁引用。程序来自已验证的 `../preflight-010aa/`，正文代码与其字节一致。三份 `metadata.json` 包含唯一归属下的先修、关联、别名、学习目标、测验和九项不与正式来源冲突的限定来源对象。尚未发表的关联题链接目录。

## 本轮实际检查

- `scripts/check-text-features-drafts.py` 从英文 MDX 提取并执行程序，再将模块注入原型的 56 项检查；另加 12 项双语结构/代码/输出/引用检查及 9 项正文手算、边界与迁移检查，总计 77 项通过。每题 `validation.json` 绑定本次稿件、元数据、检查器、原程序/检查及既存输出的 SHA。
- `scripts/check-draft-schema.mjs` 用 TypeScript AST 从实际 `src/content.config.ts` 读取唯一 `z.object` schema 表达式，以 Astro 导出的 Zod 验证六篇 frontmatter。没有维护另一份合法 kind 清单，六篇均为 `concept`。`schema-validation.json` 绑定真实 schema 与六稿 SHA。
- `tests/draft-schema.node.mjs` 的 3 项回归通过：拒绝此前错误的 `algorithm` 及其他非法字段；真实 schema 约束改变会影响检查结果；歧义或不支持的 schema 形式直接失败。
- `scripts/check-draft-mdx.mjs` 对六稿进行 MDX 和严格 KaTeX 编译，全部通过；见 `mdx-compilation.log`。此项尚不等于 Astro 页面或浏览器验收。
- 本次将现有 `scripts/lint-prose.mjs` 的扫描入口定向到本目录，在标准输入中执行原扫描逻辑，未改生产扫描器；结果见 `prose-scan.log`。人工语言质量不能由扫描结果证明。本轮是单 AI 作者逐节对照和编辑，没有人工或独立同行审校。

准备 schema 检查时，直接由 Node/tsx 导入 `src/content.config.ts` 遇到 `ERR_UNSUPPORTED_ESM_URL_SCHEME`，原因是普通 Node 没有 Astro 的虚拟 `astro:content` 模块。最终工具只提取受信任仓库的真实 schema 表达式；`astro/zod` 本身可以正常导入。没有更改生产内容集合来迁就检查环境。

## 正文核对要点

词袋正文不把 CSR 条目数当成内存字节；4×6 小例的 27 项多于 24 个稠密单元。角色交换以及 `abaca` / `acaba` 的反例分别检查 unigram 与 bigram 的信息损失。先删除停用词会改变后续相邻关系，未知特征单独核账。拟合复杂度计入空文档遍历，并声明停用词列表固定及字符串操作模型。

TF-IDF 分开命名纯 `log(N/df)`、平滑加一、非平滑加一和恒等 IDF；次线性 TF 始终使用自然对数。三种零向量原因、余弦数学无定义与检索打零分政策、参考集合变化、日志底数变化各自说明。手算 `orbit satellite` 与文档 0 的余弦为 `3/sqrt(10)`，原始点积为 `6*(ln 2)^2`，均由正文程序核对。拟合复杂度保留 N 项以覆盖空参考文档。

平滑推导包括 add-k、JM、插值 Witten-Bell、绝对折扣、单折扣插值 bigram KN，以及 KN 的经验边缘分布抵消。Stupid Backoff 在 `old` 后质量为 `61/45`，不能用于概率困惑度。Good-Turing 只作全局频数诊断，缺桶不填零，不冒充完整 Katz 或修改版 KN。12 句、36 个预测事件、9 项词表和阈值变化后的 UNK 支持范围均与程序对应。复杂度计入句数、EOS 与词表排序，并说明 Fraction 的位复杂度。

引用范围沿用 `../source-evidence-010aa.md`、`../source-downloads-010aa.json`；没有重新下载全部资料或扩张为整本书/整个库核验。九项来源保留各自阅读范围，特别区分 1998 TR 与未读的 1996/1999 版本。没有采用未核实的 TF-IDF 原创发明归属。

## 重跑与下一步

所有报告必须给出新路径，不能覆盖先前证据。三题运行例：

```sh
.venv/bin/python scripts/check-text-features-drafts.py bag-of-words --report /tmp/bow-new-report.json
.venv/bin/python scripts/check-text-features-drafts.py tf-idf --report /tmp/tfidf-new-report.json
.venv/bin/python scripts/check-text-features-drafts.py smoothing-language-models --report /tmp/smoothing-new-report.json
node --test tests/draft-schema.node.mjs
node scripts/check-draft-schema.mjs editorial/pending-010/drafts-010aa/*/{en,zh}.mdx --report /tmp/text-features-schema-new.json
node scripts/check-draft-mdx.mjs editorial/pending-010/drafts-010aa/*/{en,zh}.mdx
```

下一步从这三份实际 MDX 生成原创计算图及绑定数据；补图计算检查和双语桌面/移动渲染。然后演练正式检查、冻结原稿、合入正文和相关数据、保全旧对象、全套必要出版检查及私有备份。六篇目前没有插图，也没有站内页面或搜索索引，不能据此声称页面验收完成。短期写稿脚本仅用于初次组装，实际六篇正文已完整落仓；无需临时脚本才能续做，禁止用旧脚本覆盖本轮已修订稿。
