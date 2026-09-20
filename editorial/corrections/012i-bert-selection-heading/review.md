# BERT英文小标题：预测目标不必显式遮住

页面视觉检查定位到英文intuition小标题“The label can stay hidden even when the token stays visible”。它会使读者以为保持不变的token并未暴露答案，与原文关于unchanged selected positions的规则不符，也不对应中文“标签参与预测，不代表输入一定被遮住”。双语随后解释段本来正确。

改为“A prediction target need not be masked”，准确对应中文要点。修改只涉及一个英文h2文本，不改章节ID、正文段落、数字、公式、程序、来源、测验或任何图。依据为已核读BERT3.1的80/10/10条件分支；重新对照双语该节。检查者为单AI作者，非人工独立审校。

不改冻结候选和SHA清单。原生产、原test、原review/quality及原E2E源保留；正式测试证明冻结原件完整，以及只发生manifest列明的一次字符串替换。E2E额外断言中英正确标题。原先七流程E2E成功记录属于纠错前版本，不能代表纠错后最终版本。新schema/MDX/literal通过，后续完整类型/构建/算法与最终页面验收单列实际日志。
