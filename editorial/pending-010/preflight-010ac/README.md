# 五个原创教学程序：010ac

Python 3.12.4 / NumPy 1.26.4；最终输出见各 `*.stdout.json`，真实命令、文件 SHA 与环境见 [validation.json](validation.json)，86 项检查的完整输出见 [tests.stdout.txt](tests.stdout.txt)。代码与测试可直接运行，无需外部数据或模型 API。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010ac -p 'test_*.py' -v
.venv/bin/python editorial/pending-010/preflight-010ac/pos.py
```

| 程序 | 检查数 | 模型及独立核算 |
|---|---:|---|
| pos.py | 18 | 一阶 HMM、训练集词表/UNK、BOS/EOS、Viterbi 和前后向；小路径概率独立枚举、边界改变最优标签、长序列对数稳定性。 |
| ner.py | 20 | 词汇线性链 CRF、BIO2 硬约束/无约束、精确跨度评测、IOB1 转换；单词类型 x 加 UNK 的模型共 45 参数差分、路径枚举及大公共偏置。 |
| constituency.py | 15 | CNF PCFG 最大概率/inside/正概率树计数；独立最左推导枚举、Catalan 计数、有限树质量不足 1 的反例。 |
| dependency.py | 14 | 固定弧分数的投射依存图表；单根/多根、UAS/LAS；独立父指针枚举与后代连续性检验，非投射最优反例。 |
| contextual.py | 19 | 两层双向 tanh LM、完整 BPTT、冻结表示层混合；参数差分、方向因果性、反转性质、固定长度概率质量和混合梯度。 |

NER 与上下文程序在动态规划/softmax 前移除公共偏置，避免两个巨大近似数相减丢失真实损失。测试包含 1e20 公共偏置下仍须保留的小差异。程序各有明确输入和规模限制；拒绝不可表示的数值范围，不把任意输入都能处理作为保证。

初次 POS 测试错误地预期 500 token 概率已经下溢，实际非零值记录在 `pos-initial-check-note.json`；改用 1000 token 场景，并继续检查有限对数和归一化后验。未改解码器迎合错误预期。该记录是观察摘要，不冒充当时原始日志。

每个程序 docstring 和输出 scope 明确与原论文差异。这里的检查只针对教学原型，不能增加正式主题数。后续正文状态见 [稿件索引](../drafts-010ac/README.md)，来源核读见 [研究证据](../source-evidence-010ac.md)。
