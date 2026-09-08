# NLP 第一组的限定来源阅读

2026-09-08。补充既有 `nlp-discovery-010y.json`，不覆盖其当时“入口发现”的真实状态。下载字节、地址和 SHA 见 `source-downloads-010y.json` 与 `python-source-downloads-010y.json`；缓存读取与实际原型分别记录。没有复制上游正文、图片或实现。访问日不扩张首版事实截点 2026-09-04。

| 来源 | 实际阅读范围 | 用途与未完成范围 |
|---|---|---|
| Stanford SLP，August 19, 2026 在线稿 | 官方目录；引言 PDF 返回文本 0–159 行（前四页摘录），采用路线 58–73 和下一词条件建模 79–84；成分句法 PDF 返回 0–196 行，采用成分 40–63、CFG 64–119、NP/VP/PP 120–144、括号 191–195 | 建立任务与结构入口。没有通读两章、检查 PDF 图版、核对开头历史归属或采纳性能/轶事。两个 PDF 的实际字节已哈希；滚动 URL 不能视为永久版本链接。 |
| [UD syntax 固定提交](https://github.com/UniversalDependencies/docs/blob/f78f9b945a1c733ff5dcd48e542e97dcaa47ebe8/_u-overview/syntax.md) | 原始 Markdown 1–113 行；提交日期 2026-09-04 | 基本单根树与增强图的区别、实词中心及功能词附着。未通读全部文档、实现完整 CoNLL-U 校验或执行上游代码。 |
| [UD Number 同一提交](https://github.com/UniversalDependencies/docs/blob/f78f9b945a1c733ff5dcd48e542e97dcaa47ebe8/_u-feat/Number.md) | 原始 Markdown 1–56 行 | Number 的语言差异及 Sing/Plur/Dual。原型是小型英语第三人称现在时词表，不能代替所有语言的一致关系。许可证文件只核开头 Apache-2.0 标识，非完整许可审计。 |
| [UAX 15 revision 57](https://www.unicode.org/reports/tr15/tr15-57.html) | 返回文本 0–276 行：元数据；等价 69–103；四形式 104–154；过程概述 157–175；拼接 176–187；版本稳定性 219–231；一致性 232–249；排除开头 250–276 | Unicode 17.0.0 标准说明（2025-07-30），并非本机数据库版本。未通读 §3.11 核心标准、所有图版、余下附录或全部许可。新一轮复查重新返回 0–163 行，不扩大此前读取范围。 |
| [CPython v3.12.4 unicodedata 文档](https://github.com/python/cpython/blob/v3.12.4/Doc/library/unicodedata.rst) | 原文件 1–22、99–149 行 | UCD 15.0.0、normalize 四形式、is_normalized 与 unidata_version。固定发布标签；滚动 Python 3.12 文档现显示 3.12.14，不能据此声称本机也是该补丁版。 |
| [CPython v3.12.4 str 文档](https://github.com/python/cpython/blob/v3.12.4/Doc/library/stdtypes.rst) | 原文件 1632–1648 行 | casefold 相对 lower 的区别和 ß 展开。先前读到的 1440–1468 为 range 类，不作为规范化依据。尚未引用未读的 split/str 其他章节。 |
| [IR book 多项式朴素贝叶斯](https://nlp.stanford.edu/IR-book/html/htmledition/naive-bayes-text-classification-1.html) | 返回文本 4–65 行 | 类先验、词条件似然、对数求和和加一平滑；公式图片部分替代文本有限，原型公式通过小算例与概率和另行检查。复用既有来源 ID `ir-naive-bayes`，不改旧来源对象。 |
| NLTK book | 完整书目索引及先前引言搜索摘录；定位提交 02d0f6225ca2b56b8e43dcc5728cfed1359a3efa（2026-06-03） | 仍是扩展线索，没有读取该提交的章节。索引 CC BY-NC-ND 3.0 US 标识不等于全许可审查，不复制书中素材。 |

官方 Unicode 15.0.0 测试文件只作为离线数据：先核头部版本，再运行仓库的独立检查器；19074 行被程序解析不等于人工逐行审阅。具体 SHA、实际 Python 和检查范围见 `preflight-010y/unicode-conformance.json`。

结构篇若讲到形态、语义或语用，仍需补读相应权威资料；目前依存和 Number 来源不能独自支持整个语言学范围。不得把入口索引写成已读章节或把成功下载写成全文复核。
