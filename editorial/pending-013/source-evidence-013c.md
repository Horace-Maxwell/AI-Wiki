# 013c 解码：来源、范围与原创实现

2026-09-20，单AI作者检查，不是独立人工评审。六篇原论文的方法页已实际查看，共13页；下载及文本哈希见pdf-downloads-013c.json，图像哈希与逐来源范围见source-visual-reading-013c.json。原论文及页面图不复制进仓库。

| 来源 | 实读范围与借鉴 | 未覆盖 |
|---|---|---|
| Leviathan等，ICML2023 | 2.2文字，PDF3/4的2.3、算法1、接受质量、iid块长期望与成本假设；目标p/草稿q | T5和GPU速度复现 |
| Chen等，v1 | PDF3/4算法2、条件评分、修正拒绝与硬件条件；该文目标q/草稿p与本站相反 | Chinchilla基准 |
| Holtzman等，v2/ICLR2020 | PDF4–6：3.1核定义/归一化，3.2 top-k、3.3温度及4.1设置 | 通用最优参数、跨任务质量保证 |
| Fan等，ACL2018 | PDF5/6：5.4 top-10、温度与150词故事设置 | 训练/翻译/故事基准复现 |
| Hokamp与Liu，ACL2017 | PDF3/4图3、算法1、时间/覆盖轴、open/closed与短语延续；补读3.1/3.2覆盖、连续性及子词文字 | 完整GBS翻译系统 |
| Post与Vilar，NAACL2018 | PDF3/4的3–3.3、图2、固定总束宽、覆盖组、候选、短语回退和重分配 | 完整DBA或普适常数复杂度结论 |

GitHub三个截点前固定提交见github-sources-013c.json。实读各README前32行和LICENSE前5行：ari-holtzman/degen为作者项目，GPL3；chrishokamp/constrained_decoding为作者参考实现，MIT；romsto/Speculative-Decoding是社区实现，MIT，不能冒称作者官方实现。只用来校准实现入口与教学缺口；未运行、翻译或复制上游代码。六个Source为新对象；共享来源在四题间复用。

四个原创NumPy程序分别执行真正分块拒绝采样、稳定温度变换、截断规则和短语有限状态搜索。28独立原型检查通过，包括全部27种三词元输出的分支精确概率、有限差分导数、极端数值、最短核、操作顺序、穷举合法质量与条件概率连乘。stdout与程序留在preflight-013c。

首次28检查有3项失败：NaN草稿成本未拒绝、异号极端logit相减溢出、原0.75阈值未构成顺序反例。原程序/失败日志保留于preflight-revisions-013c/initial-boundaries及prototype-tests-013c-initial.txt。分别增加有限性校验、仅对溢出条目先除后减、将例子阈值改成0.6；未弱化断言。修后28检查见reviewed日志。原型检查不替代完整MDX与出版验证。
