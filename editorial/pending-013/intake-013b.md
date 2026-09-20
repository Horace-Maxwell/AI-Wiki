# 013b：上下文与注意力六题

2026-09-20。稳定ID：context-windows、long-context、kv-cache、multiquery-attention、grouped-query-attention、flash-attention。共享来源按research-inputs-013b缓存，PDF下载与仓库固定版本见pdf-downloads-013b.json、github-sources-013b.json。缓存不是核读；方法、公式、实验条件与源码阅读范围须另记。

主题分工：窗口讲词元预算和可见性；长上下文讲位置和有效利用；KV缓存讲增量等价、显存和失效条件；MQA讲多query共享KV；GQA讲分组及均值转换的局限；FlashAttention讲在线softmax和分块精确计算。避免重复旧注意力、RoPE与缩放教程。

拟用Transformer-XL、Lost in the Middle、Shazeer MQA、GQA、FlashAttention初版和PagedAttention初版；作者仓库仅固定README/许可缓存，未经审读或执行。正文至少两项实际支持论点的来源，复用旧Source时保留原对象并另记新增阅读位置。原创小程序验证数学和边界，不把NumPy执行计作GPU性能复现。
