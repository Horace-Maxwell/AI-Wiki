# 012h：掩码、位置与语言模型架构

六题：causal-masking、positional-encoding、rotary-embeddings、relative-position、encoder-only-models、decoder-only-models。按先修复用多头注意力和已有Attention v5来源；单代理连续编写，不重复通用Transformer正文。

计划分别说明：可见性与目标移位/缓存矩形mask；绝对位置及置换/外推；旋转相对内积与范数；相对key/value和偏置；双向编码与遮蔽目标；因果解码与概率链/缓存。原创小模型采用可独立枚举、代数验证及训练的任务。BERT/GPT后续专章另写历史、实际训练与消融，架构篇聚焦共同机制。

已搜索定位Shaw NAACL2018、RoFormer、BERT NAACL2019和GPT2作者报告；下载清单另含RoBERTa、T5。当前仅为来源发现和下载计划，尚未核读本组原文或编写正文，不计完成主题。正式研究将记录具体版本、页节和实际读取范围；既有Attention来源只能按已读范围复用。
