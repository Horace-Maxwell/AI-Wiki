# 013b：上下文与注意力的共同研究

2026-09-20；单AI作者。六个新论文对象、一个原Source精确复用。13张方法页实际查看，页码与图片SHA见source-visual-reading-013b.json；下载/提取哈希见pdf-downloads-013b.json。实际只读所列范围，不把缓存或搜索摘要算作阅读全文。

| 来源 | 实读范围 | 支持内容与边界 |
|---|---|---|
| Transformer-XL ACL2019 | 3.1—3.2及3.3开头，PDF3实看 | 固定分段、上下文碎片、停止梯度的状态递归；不是无条件无限上下文，也不同于普通解码KV缓存 |
| Lost in the Middle TACL2024 | PDF2/3实看，图1与2.1；另读2.3提取文本 | 改变证据位置/文档数、2655个NQ-Open案例与干扰文档构造；U形表现限作者受测任务/模型，本站手写edge读者不是复现 |
| Shazeer MQA v1 | 2.1、2.3.1、2.4、3—3.1；PDF4/5/6实看 | KV跨查询头共享、增量解码形状和特定假设下带宽；初版伪代码有M/x与O/o不一致，本项目按数学原创实现，不照抄运行 |
| GQA EMNLP2023 | PDF1/2实看，2—3.1 | 组内均值转换后继续预训练、G=1/H端点、T5.1.1及作者5%条件；本站只测转换误差，不宣称继续训练或质量恢复 |
| FlashAttention v1 | PDF4/5/6实看，2.2—3.2、算法1、定理1/2 | 在线最大值/归一化、重计算与依赖SRAM的IO界；稠密算术仍二次，NumPy前向不是CUDA性能复现 |
| PagedAttention v1 | PDF3/4实看，2.1—3.1 | prefill/decode、依赖前缀的KV、逻辑字节数与碎片；未读完整分页算法或复现分配器 |
| Attention Is All You Need v5 | 精确复用attention-original-v5及既有3.2.1—3.2.3阅读记录 | 缩放注意力与输出投影；未改旧Source、未宣称本轮重读/复现 |

三个作者项目固定版本见github-sources-013b.json。实际读Transformer-XL README全部34行，Lost-in-the-Middle与FlashAttention README前35行，以及各LICENSE前5行：分别Apache2、MIT、BSD3标题。它们用于定位实现/评测组织；未执行安装命令、核读内核源码或复制图文。FlashAttention仓库含后续版本介绍，本文限定2022初版原理，不把新版硬件要求倒推到初版。

六个原创程序及36独立检查见preflight-013b与prototype-validation-013b.json。预算模型按空格计教学词元；边缘读者的漏检是显式编程规则，不伪装神经网络发现；两层KV程序验证因果前缀等价与淘汰差异；MQA用独立标量循环核验；GQA核均值的投影空间最小二乘性质与输出不等价；块softmax用分块、极端分数、随机mask和手算39/7验证。

Flash程序为可审计而保存每行轨迹及完整布尔mask，故其整个Python进程并非线性内存证明；peak_score_elements仅统计单个当前score块，不能当进程峰值。KV程序反复vstack复制，不是高性能缓存分配器。所有时间/字节/误差标签应沿用这些范围。

配置检查先拒绝错误先修ID，未写任何稿件；根据真实目录纠正三处ID，保留原配置于preflight-revisions-013b/catalogue-id。正文与图示、出版验收另记，不提前增加603/1206计数。
