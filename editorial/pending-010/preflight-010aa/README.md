# 平滑、词袋与 TF-IDF：三个计算原型

2026-09-08。三个完整程序均由本仓库原创，只依赖Python标准库。56项检查通过：词袋18、TF-IDF18、平滑20。完整实际输出、最终代码/测试哈希与运行环境见 `*.stdout.json`、`tests.stdout.txt`、`validation.json`。尚无这三题的双语MDX、图、冻结或生产登记，不增加正式计数。

| 程序 | 解决的教学问题 | 明确边界 |
|---|---|---|
| `bag_of_words.py` | 训练限定词表、CF/DF、CSR计数与二值存在、未知特征、线性分数；词序和停用词反例 | 输入已切分且保留大小写/Unicode形式；不是CountVectorizer克隆、训练分类器或真实内存基准。4×6小矩阵有11个非零、27个CSR数值/索引项，反而多于24个稠密单元，不能靠“稀疏”一词保证节省内存 |
| `tf_idf.py` | IR书纯log、scikit-learn加一/平滑公式、TF变化、L1/L2、点积/余弦、零向量、参考集合变化 | 参考集合显式指定，transform/rank不重拟合；向量为便于手算的稠密列表。未调用scikit-learn，不声称默认分词或完整API等价。零余弦为undefined，检索另声明打0分政策 |
| `smoothing.py` | MLE、加k、线性插值、Witten-Bell、绝对折扣、单折扣插值bigram Kneser-Ney、Stupid Backoff与Good-Turing诊断 | 用精确Fraction核对小模型概率质量，参数按其十进制往返表示解释；对数仍为浮点。只实现bigram，不冒充修改版KN、完整Katz或高效生产语言模型。未归一化Stupid Backoff不接受概率困惑度评测 |

词袋例子的角色交换在unigram下相同，bigram可区分；但`abaca`和`acaba`的bigram袋仍相同。删除not会合并不同输入，还可能创造新的相邻词对。检索或分类质量不能从这些碰撞与结构计数直接推出。

平滑使用12句原创语料、36个预测事件、12种bigram、9项目标词表。quay出现8次但只有1种前驱，route出现3次却有3种前驱。单折扣KN在四个指定折扣下精确保持训练目标边缘分布；Stupid Backoff在old之后总质量为61/45，不能当概率分布。预留但未训练的UNK在不少平滑方法下仍为零；真实低频映射产生UNK计数后，支持范围才改变。开发集仅选择给定有限权重网格，测试集不参与选择。

保留两次失败：词袋的fsum溢出原本暴露为未转换的OverflowError，现统一报告ValueError；平滑中的`max(..., 0)`会在截断到整数0后经除法产生float，破坏精确分数并令对数评分出错，现使用Fraction(0)。测试没有放宽精度来掩盖问题，原失败日志分别为 `features-first-failed.log` 和 `smoothing-first-failed.log`。

```sh
.venv/bin/python -m unittest discover -s editorial/pending-010/preflight-010aa -p 'test_*.py' -v
```

下一步写三题完整双语正文，并把程序从最终MDX直接执行。冻结前必须核对真实schema允许的kind以及正式测试的作用域/导入，不能把“MDX能编译”当成生产验收。来源位置与版本见上层 `source-evidence-010aa.md`；上游原文、PDF页图和源码缓存不分发。
