# 010ab：词向量双语稿（未出版）

Word2vec、GloVe、fastText 三个独立主题的六篇完整双语 MDX；当前均为 written，尚未制作图、冻结或生产登记。正式内容仍为 492 主题、984 篇，第十批 42/50。

每题四道附解释的练习，显示公式分别 9/8/8 组，共 25 组；13 项互不冲突的限定来源。程序与已提交的 preflight-010ab 原型逐字一致。数学检查直接执行 MDX 程序：每题 27 项，共 81 项通过，包括 60 项原型梯度/边界测试，以及正文结构、实际输出与新增解释的数学核算。这是单 AI 作者检查，不是人工或独立同行审校。

## 当前证据

- word2vec/validation.json、glove/validation.json：各 27 项，文件指纹与当前稿一致。
- fasttext/validation-current.json、tests-current.log：补充 softplus 与 sigmoid 定义后的 27 项检查；validation.json 保留此前版本结果。
- schema-validation-current.json：直接使用生产配置的六稿 schema 校验；schema-validation.json 是补定义前的历史结果。
- mdx-compilation-current.log：六稿严格 MDX/KaTeX 编译通过；先前日志保留。
- prose-scan.log：有限套话扫描通过，不证明完整文风或事实正确。

2026-09-08 核对当前报告中的全部文件 SHA 与真实文件，包含代码、元数据、检查器、原型输入及生产 schema；全部匹配。尚未完成的图、浏览器与正式出版测试不能由这些报告替代。

## 关键口径与续做

Word2vec 区分每事件平均与论文每中心词平均、固定 SGNS 目标与语言模型概率、C 实现跳过正样本命中与条件重抽；Huffman 给出三叶树平均深度反例，不使用不成立的精确 log 上界。

GloVe 明确正计数半平方和、教学 xmax=3 与论文 100、对称距离计数、零格不是零回归目标，以及保留交叉得分但改变词间余弦的参数变换。

fastText 区分子词模型与监督分类、字符子串与词 n-gram、论文 sum 与固定版本库 mean、严格梯度与作者缩放、平方根负采样、重复哈希桶、OOV 原始子串与实际更新行。训练损失下降不表示语义质量。

下一步：从当前正文程序生成双语计算图，检查数值、标尺与真实显示；只插入图及对应图注，保留原稿。随后演练正式路径测试和真实 schema，再冻结与登记。不要重跑临时写作器覆盖稿件；可复用检查器为 scripts/check-word-vector-drafts.py，要求新报告路径。
