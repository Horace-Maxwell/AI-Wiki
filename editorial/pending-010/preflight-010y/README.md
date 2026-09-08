# NLP 第一组：可运行的教学原型

2026-09-08。三个程序均为本仓库原创，仅标准库依赖。此目录是写稿前的计算依据，不是已出版正文，不增加主题、文章或正式示例计数。Python 3.12.4，`unicodedata.unidata_version` 为 15.0.0。

| 程序 | 教学问题 | 实际检查与边界 |
|---|---|---|
| `nlp_tasks.py` | 输入表示丢掉的信息还能被分类器恢复吗？ | 15 项检查；训练来源与测试来源分开，完整多项式朴素贝叶斯、固定二分类 macro-F1、有限集合上的表示上界。24 条训练、每条件 16 条测试；所有句子为合成 ASCII 英语，不是自然语言理解基准。 |
| `linguistic_structure.py` | 同一句话为什么可以有两种结构？ | 14 项检查；给定成分树的叶序/跨度、基本依存树的根和环、有限特征域交集。不是解析器，不检查语法规则，不把主语/宾语等同语义角色。 |
| `text_normalization.py` | 合并字符串时究竟舍弃了什么？ | 15 项检查；四种 Unicode 形式、大小写折叠、空白、碰撞、原文账本与偏移反例。调用 Python 标准库，没有从零实现 Unicode，也不是 Unicode 17 实现。 |

运行：

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010y -p 'test_*.py' -v
.venv/bin/python editorial/pending-010/preflight-010y/nlp_tasks.py
.venv/bin/python editorial/pending-010/preflight-010y/linguistic_structure.py
.venv/bin/python editorial/pending-010/preflight-010y/text_normalization.py
```

`validation.json` 绑定此次程序、测试与输出；`tests.stdout.txt` 保留实际运行结果。三个 `*.stdout.json` 是程序完整输出，不是手写预期。固定数值主张需要在正式 MDX 中再次运行后才能转为文章证据。

`unicode-conformance.json` 是另一项已执行检查：官方 Unicode 15.0.0 `NormalizationTest.txt` 的 19,074 行五列关系，加上不在 Part1 的 269,690 个已分配标量的恒等性，共 1,460,240 次比较。只验证 `unicode_form`；不覆盖额外大小写/空白政策，不证明所有任意序列，不是第三方认证。文件下载地址与 SHA 在上层 `source-downloads-010y.json`；数据缓存不随仓库分发。

复查一致性时，传入已校验版本的官方数据，另选新的报告路径，保留旧报告：

```sh
.venv/bin/python scripts/check-unicode-conformance.py /path/to/NormalizationTest-15.0.0.txt --report /tmp/new-normalization-check.json
```

原型保留失败：词袋在转折条件准确率 0.5，末分句政策达到 1；两者在此否定条件都为 0。这个结果只能解释所声明的有限句子及标签规则，不能外推为真实评论性能。规范化的三种政策把 18 个不同原串分别映成 17、13、11 个键；这衡量字符串区分的合并，不自动判定合并正确。`Straße Café` 的旧跨度 `[7,11)` 在折叠后会切成 `" caf"`；示例只显式重定位已知目标，不实现通用标注对齐。

后续：完成三篇双语论证和配图、核对所需来源、执行最终 MDX，再冻结、注册和验收。不能把原型检查回填为已完成正文审校。
