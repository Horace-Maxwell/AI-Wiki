# 012i：共享预训练来源的七题

候选七题：encoder-decoder-llm、bert、gpt、t5、pretraining-objectives、next-token-prediction、masked-language-modeling。因来源高度重叠，本组扩大到七题，减少重复研究；不降低逐篇独立问题和双语标准。

已搜索定位GPT原始2018报告、GPT-3 NeurIPS2020、BART ACL2020、Masked Language Model Scoring ACL2020。原BERT/T5/GPT2/Attention缓存可按新章节继续核读；已有Source对象只能精确复用，新增读取范围另外记录。下载及仓库清单仅用于发现/缓存，尚未读本组新原文或写新稿，不计完成。

拟区分：编码解码器的源/目标信息路径与交叉注意力；BERT的实际训练流程和历史消融；GPT的预训练/微调与示例条件化脉络；T5的文本到文本与span sentinel序列；不同预训练目标可见的信息及规范化；next-token的移位、文档打包与评测单位；MLM目标选择/破坏和伪似然评分。不要重复012h通用编码器、解码器或mask正文。具体小模型在核读后确定，保持非AI/简单基线与真实简化范围。
