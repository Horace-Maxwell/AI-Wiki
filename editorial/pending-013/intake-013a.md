# 013a：先把训练预算和训练数据说清楚

下一组三题：compute-optimal-training、data-mixtures、data-deduplication。其后依目录推进context-windows、long-context、kv-cache及注意力/解码优化，避免把同一篇长上下文概述拆成重复主题。

- compute-optimal-training：在已拟合损失曲面上加入明确训练算力约束，推导N/D分配及数值检查，区分训练最优与含推理成本的部署最优。复用012j Kaplan/Hoffmann指定v1缓存，但必须补读约束优化相关页，旧Source不静默改。
- data-mixtures：区分文档占比、词元占比、抽样频率和目标风险；用真实小模型展示域配比改变，解释DoReMi的代理/参考模型/超额损失。一般混合策略与DoReMi个案分开，不保证任何混合普遍最佳。
- data-deduplication：精确/近重复、重复子串与文档、去重和跨划分泄漏；小语料实现确定性保留策略及独立核算。不能把去重写成完整隐私保证或把哈希碰撞当文本相等。

2026-09-20已查看NeurIPS2023 DoReMi、ACL2022 Lee去重、PMLR162 Kandpal去重隐私的正式入口/摘要，确认原始PDF与作者项目。三PDF及两仓库固定README/LICENSE已缓存；**尚未核读新PDF方法、未写正文或程序**。下载报告只证明取得资料，不计研究完成。

缓存`/private/tmp/aiwiki-training-data-013a`；清单`research-inputs-013a`、`pdf-downloads-013a.json`、`github-sources-013a.json`。DoReMi仓库固定7cde52d1848737aa967ecbdb9e643cf334de160d，去重项目固定4e9888ac3f95dc4f6169867a04c4c19df02dafe3，访问/截点记录见报告。网页当前README内容仅作发现，未把它冒充该固定版本的方法读取；不执行上游安装脚本。可复用GPT3会议版已缓存的数据混合段落，复用前定位实际读取范围。

公开原始来源：

- [DoReMi NeurIPS2023](https://proceedings.neurips.cc/paper_files/paper/2023/file/dcba6be91359358c2355cd920da3fcbd-Paper-Conference.pdf)
- [Lee等 ACL2022](https://aclanthology.org/2022.acl-long.577.pdf)
- [Kandpal等 ICML2022](https://proceedings.mlr.press/v162/kandpal22a/kandpal22a.pdf)

另发现Lost in the Middle TACL2024与Shazeer2019快速解码入口，留作随后上下文/缓存主题；没有为这些条目宣称PDF读取或正文进度。
