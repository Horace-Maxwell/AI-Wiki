# 012i：共享预训练资料，七题独立范围

2026-09-20，单AI作者，事实截点2026-09-04。七题为编码解码语言模型、BERT、GPT、T5、预训练目标、下一词元预测、掩码语言建模。生产仍589题/1178篇。本记录支持实际核读范围，不是全文审查或自然语言基准复现。

## 原始资料及读取范围

- 原GPT2018报告：核读作者页、3.1—3.3、4.1，实看PDF3。先语言模型预训练，再有监督任务适配；辅助LM项；任务输入变换、学习式位置嵌入。采用最小化负对数的统一符号，不能把论文最大化式直接混用。未采用基准成绩。
- GPT-3 NeurIPS2020会议版：作者页、第2节四设置定义及2.1—2.4，实看PDF3。few-shot为推理条件，无权重更新；不采用本次文本中出现的基准数字。与仓库brown-gpt3-2020-v4的arXiv v4是不同版本，新Source单独登记。
- BART ACL2020：作者、2、3.1—3.3，实看PDF2/3（出版页7872/7873）。双向编码破坏文档、因果解码原文；cross-attention读取编码器最后隐层；单mask片段与Poisson长度，允许零长度插入。本组没有运行BART。
- Masked Language Model Scoring ACL2020：作者、PLL定义、2.1—2.3；PDF2/3实看（2700/2701）。逐位置mask再求和；可并行但有多份输入；PPPL分母与词表约束。原文将MLM联系伪似然，不将其叙述强化为任意神经条件都必然相容、条件乘积自动归一化。无ASR/翻译成绩复现。
- 复用BERT NAACL2019原对象contextual-bert-2019-scoped；追加核读3.1的15%选择与80/10/10条件破坏、NSP50/50规则、5.1/Table5，实看PDF8（4178）。本文只定性说明原作者的消融，不取表中成绩比较。先前012h已看PDF4。原Source备注/访问日期不改。
- 复用T5 JMLR2020原对象positions-t5-jmlr2020；追加核读2.4文本接口、3.1.2训练、3.1.4目标、3.2.1架构、3.3.4片段长度及3.7开头最终目标。实看PDF13/16/24。基线独立删词并合并相邻缺口，最终配置15%/平均3不同；500/75/25只做长度算术，不宣称复现性能。原Source此前只记录位置偏置范围，新增读取范围必须另外放逐题review locator。
- GPT2与RoBERTa复用012h已核读同版本Source对象，范围和限制仍见source-evidence-012h.md；不把旧读取说成本轮重新读全篇。

缓存/private/tmp/aiwiki-pretraining-012i；BERT/T5缓存/private/tmp/aiwiki-position-models-012h。pdf-downloads-012i.json只证明下载；source-visual-reading-012i.json单独绑定十个实际查看的页面图哈希。第三方PDF、页面图和代码均不入仓库分发。新资料4项+旧对象4项，共8去重来源；每题至少两项。

## GitHub借鉴范围

实际读三份固定README开头及LICENSE开头：openai/finetune-transformer-lm@a69b5c43b0452462890bca8ff92fb75dee9290cf（README全文短文；MIT开头）；google-research/text-to-text-transfer-transformer@6819e989bb733171706b9228d05468a4230e14c0（README前32行；Apache2开头）；awslabs/mlm-scoring@a8fd29f3ca666da386be91eb7c319027603c58a4（README前32行；Apache2开头）。用于发现实现接口及复现限制：原GPT仓库承认运行非确定性；T5旧TensorFlow库转向T5X；MLM仓库支持评分/候选重排。没有执行上游、复制实现或凭README断言复现成功，没有审查完整许可条款。固定提交和缓存哈希在github-sources-012i.json。

## 独立目标与原创程序

| 主题 | 本题要回答的问题 | 原创程序及限制 |
|---|---|---|
| encoder-decoder-llm | 源与目标的信息路径为何分开 | 3参数位置query交叉注意力读出；恒等编码器、独立输出因子，不是完整Transformer |
| bert | 预训练样本、选中标签和破坏有何区别 | Bernoulli教学选择器及两主题NSP精确Bayes枚举，不冒充原生成器舍入或自然语言训练 |
| gpt | 微调与上下文示例改变何物 | 单参数逻辑梯度训练与独立固定双规则Bayes条件化；不当作GPT内部机制或两种适配的受控性能比较 |
| t5 | 哨兵目标怎样构造/恢复/计数 | 给定片段的变换及严格逆变换，穷举32选择集；未实现原随机span sampler，计数不含EOS |
| pretraining-objectives | 不同条件信息下损失为何不能直接排名 | 三比特含噪奇偶分布，精确条件熵与条件互信息，非训练结果 |
| next-token-prediction | 打包、边界、EOS和平均单位怎样进入目标 | add-one bigram、文档感知mask、结束概率枚举，非大模型性能 |
| masked-language-modeling | 可见词片怎样改变PLL和重排 | 四个人工双词片单词，精确条件与整词遮蔽；没有调用BERT或评测自然语言流畅度 |

42独立检查初次通过：交叉注意力3参数与逻辑权重中心差分、NSP枚举、哨兵所有32子集往返、熵恒等式、EOS几何级数、打包隔离、PLL独立/相关反例及错误输入。prototype-validation-012i.json绑定七程序、输出和实际日志；程序不是完整预训练复现。

唯一前置配置失败：不存在cross-attention目录ID，保存原脚本后改用已有attention；同时将information-entropy改成实际entropy。settings写入前就拒绝，未修改正文或生产关系。记录在preflight-revisions-012i/catalogue-ids。一次读取schema --help因其要求--report而报错，没有执行内容检查或覆盖文件；之后按真实接口六稿全部通过。
