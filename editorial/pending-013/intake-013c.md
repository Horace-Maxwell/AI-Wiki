# 013c：解码与采样四题

按第13批顺序续写speculative-decoding、sampling-temperature、top-k-top-p、decoding-constraints。六篇原始论文与三个GitHub固定README/许可已缓存，见research-inputs-013c、pdf-downloads-013c.json、github-sources-013c.json。当前只完成发现/下载和方法位置检索，未核读新方法页、编写正文或运行新算法，不能据缓存声称研究已完成。

- 推测解码：Leviathan ICML2023与Chen arXiv v1；重点核验接受率、拒绝后校正分布、整块验证、支持集/零概率，以及“分布相同”不等于同种子逐token相同。教学模型需解析分布和抽样核验，速度只在明确成本假设下估算。
- 温度：Holtzman v2与Fan ACL2018；从logit/T解释熵、极限、并列最大、数值稳定和条件分布，不把调温等同校准或质量保证。
- top-k/top-p：Fan与Holtzman；阈值交叉项、平局规则、归一化与温度操作顺序，比较固定数量和动态概率质量。旧sampling实验可作线索，但不覆盖本篇独立论述。
- 约束解码：Hokamp/Liu ACL2017与Post/Vilar NAACL2018；先核词汇短语约束、网格/动态beam分配、约束满足与最优性边界；原创有限模型用穷举对照，区分局部mask和对全序列条件化的分布。

GitHub定位：ari-holtzman/degen和chrishokamp/constrained_decoding为作者项目；romsto/Speculative-Decoding为社区实现，不能称作者源码。截点前固定提交已在缓存报告登记，未执行任何上游安装或训练命令；正式技术结论回到原论文。

先按来源重叠一次核读，再完成四对原创正文和独立程序，集中校验。不要重跑013b出版脚本覆盖冻结稿。预览4323复用，静态页面测试独占4325。下组指令微调与参数高效微调再开独立来源组，避免把解码推理与训练方法混为一篇。
