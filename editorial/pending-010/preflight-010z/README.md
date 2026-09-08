# 分词、词形与 n-gram：计算原型

2026-09-08。三个原创标准库程序及实际输出已保存；47 项测试通过，具体文件 SHA 与 Python 版本见 `validation.json`。这些是写稿依据，没有登记为正式文章或增加出版计数。

| 程序 | 已核对范围 | 不支持的外推 |
|---|---|---|
| `tokenization.py` | 三种边界政策、原串重建、码点/UTF-8 跨度、有限加权词典的贪心与动态规划；15 项测试包括独立枚举短串切分 | 不是 Unicode 字素规范实现、通用语言分词器或语料准确率；金标准显式指定 |
| `stemming_lemmatization.py` | 1980 Porter 全部后缀步骤、条件、最长匹配、阶段输出；有限词形表保留歧义；15 项测试 | 不是 NLTK 默认扩展、Porter2、WordNet 或训练所得消歧器 |
| `ngram_models.py` | 训练集限定词表、1—4 阶、MLE/加性平滑、每句一次 EOS、对数评分、事件加权困惑度、采样终止；17 项测试 | 原创四句语料不证明真实语言性能；不同词表困惑度不能直接比较 |

运行全部原型检查：

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010z -p 'test_*.py' -v
```

各 `*.stdout.json` 是最终程序的完整实际输出。测试曾把 `seated` 的步骤 1b 中间结果错误写成 `seat`；根据 AT→ATE 条件，正确中间结果是 `seate`，步骤 5a 才产生 `seat`。只修正了测试预期，并补最终结果断言；原始失败保存在 `morphology-first-failed.log`，没有修改算法来迎合错误预期。

`porter-reference.json` 另记录固定 Snowball 数据比较：42,603 对中，42,589 对属于本程序的小写 ASCII 输入域，全部最终词干相符；14 对不支持，未偷偷规范化或计为通过。该比较不覆盖全部可能字符串，也不能代替阶段规则检查。官方数据只在外部缓存，仓库保存 URL、版本、SHA 和原创检查器 `scripts/check-porter-reference.py`。重新核对请指定新的报告路径，不覆盖旧证据。

来源与实际读取范围见上层 `source-evidence-010z.md`。后续必须在双语 MDX 中重新执行同一程序，补章节、练习、图、审校与页面检查后再出版。
