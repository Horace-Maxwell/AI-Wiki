# 012c：StyleGAN、归一化流与Real NVP

2026-09-20。基线cd5a79e4556092b23a40f76020e5beb7a3740c85；仍为558主题/1116篇。本记录是单AI作者的限定核读和计算自查，没有人工/独立同行审校。三原型不计作正文或论文导读。

| 主题 | 独立问题 | 来源与借鉴点 | 尚缺 |
|---|---|---|---|
| stylegan | 风格、空间噪声和截断各改变什么？系列版本为何调整归一化？ | StyleGAN1架构/混合/截断、StyleGAN2权重解调、StyleGAN3摘要；固定作者源码 | 完整双语、习题、计算图、正式候选 |
| normalizing-flows | 变换样本时怎样守住概率质量并学习密度？ | Rezende/Mohamed有限流、Real NVP变量替换；原创CDF/解析MLE/非双射反例 | 同上；不代替具体耦合算法篇 |
| realnvp | 如何同时快速求逆、求密度和更新参数？ | 原论文耦合/交替掩码；固定nflows实现对照 | 同上；不重复一般变量替换篇 |

## 读到的位置

下载URL/版本/访问时间/SHA在source-downloads-012c.json、page-downloads-012c.json；原PDF和页面留在研究缓存/private/tmp/aiwiki-style-flow-012c，不进入产品。下载不表示全文阅读。

- [StyleGAN1 v3](https://arxiv.org/abs/1812.04948v3)，Karras、Laine、Aila；首投2018-12-12，所读v3为2019-03-29。核读§2映射、AdaIN、学习常量/噪声，§3.1混合选段，§3.2部分随机细节说明，附录B截断。实际查看PDF第2、8页；确认8层512维映射、逐特征图尺度/偏置、4×4×512常量、共享单通道噪声配通道系数，以及w均值附近收缩。没有核全基准、全部附录或证明风格必然解耦。
- [StyleGAN2 v2](https://arxiv.org/abs/1912.04958v2)，Karras、Laine、Aittala、Hellsten、Lehtinen、Aila；首投2019-12-03，v2为2020-03-23。核读第3页图2及式1–3并实看该页：输入通道调制、输出通道解调、iid单位标准差假设；与数据依赖的实例归一化不同。不声称复现图像结果或核读全部路径长度正则。
- [StyleGAN3 v4](https://arxiv.org/abs/2106.12423v4)，Karras等；首投2021-06-23，v4为2021-10-18。只读摘要，支持“作者讨论混叠导致纹理依附坐标，并以连续信号解释与等变性处理”的版本目标。PDF约28MB超过既有25MB缓存上限，未下载、未声称读取架构或证明。
- [Variational Inference with Normalizing Flows](https://proceedings.mlr.press/v37/rezende15.html)，Danilo Jimenez Rezende、Shakir Mohamed，ICML2015，PMLR37:1530–1538。实际查看PDF第3、4页，重点核§3及§3.1式5–8：双射、绝对雅可比、有限复合、生成方向logdet扣减；文中用于变分后验。第4页右栏连续流不是本组模型或完整核验范围。不把2015论文说成变量替换或全部流方法的首次发明。
- [Real NVP v3](https://arxiv.org/abs/1605.08803v3)，Dinh、Sohl-Dickstein、Bengio；首投2016-05-27，v3为2017-02-27，ICLR2017。核§3.1编码方向、§3.2–3.3式4–8及§3.4–3.5掩码/复合选段，实看PDF第4页三角雅可比与式4–6；式8–12由layout文本阅读。矩阵绝对值还由Rezende/Mohamed第4页交叉核对。未核图像预处理、全部多尺度细节、位深或bits/dim基准。

## 固定GitHub对照与许可

身份/许可文件哈希在github-sources-012c*.json，路径发现与4份源码SHA在github-trees-012c.json、github-files-012c.json。无上游代码、权重、数据执行或复制。

- [NVlabs/stylegan](https://github.com/NVlabs/stylegan/tree/1e0d5c781384ef12b50ef20a62fee5d78b38e88f)，2021-10-28。读取networks_stylegan.py第247–282行和490–505行：ε稳定的实例归一化、风格尺度+1、单通道噪声及逐通道权重、epilogue次序。根许可头和前段识别CC BY-NC4.0，未作完整许可法律审查；它不是无条件商用开源代码。
- [NVlabs/stylegan2](https://github.com/NVlabs/stylegan2/tree/bf0fe0baba9fc7039eae0cac575c1778be1ce3e3)，2021-10-28。读取networks_stylegan2.py第89–126行：输入风格调制、按输出通道的权重平方和解调、融合与非融合路径。根NVIDIA Source Code License-NC前段至§3.3，明确非商业限制，不称已全面审计。
- [bayesiains/nflows](https://github.com/bayesiains/nflows/tree/5d22344436a4a5f4c3b93a3b99322a6bfe374c08)，2024-12-27。MIT全文已读，README前45行；读flows/realnvp.py全文及transforms/coupling.py第210–250行。SimpleRealNVP使用交替一维特征掩码、不做多尺度；这里的一维输入是向量布局，不是仅一个标量。默认尺度是sigmoid(raw+2)+.001，与论文exp(s)不同。它是后续维护者库，不是原论文作者实现；本组原创模型采用exp(.8tanh(...))，须独立说明。
- 最初发现线索laurent-dinh/real-nvp返回404，失败保留于github-sources-012c.json；没有冒充取得该仓库，也没将搜索片段中的旧tensorflow路径当成已读原作者代码。

## 本阶段计算

[独立推导](preflight-012c/derivations.md)对应normalizing_flows.py、realnvp.py、stylegan.py。37项原型检查覆盖83个参数差分、CDF/质量积分、负行列式、双原像、逆变换、独立数值雅可比、掩码、风格混合/噪声/截断、AdaIN的ε和相关输入解调反例；初次即通过。不是全尺寸GAN或图像流复现。

Real NVP留出NLL变差是保留的真实教学结果，不是执行失败；不能为了漂亮曲线换种子隐去。无生产正文、Source注册、冻结或出版变化；本阶段无需全站构建或新预览标签。
