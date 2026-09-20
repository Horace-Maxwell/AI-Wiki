# 012d：DDPM、DDIM、score matching与score SDE

2026-09-20。基线334cdd414bd804972c27f692576d3ecb491e288c；生产仍561主题/1122篇。这里记录单AI作者限定核读及四个原创计算原型，不计入正文、论文导读或正式技术审校。

| 主题 | 独立问题 | 实际来源与借鉴点 | 待完成 |
|---|---|---|---|
| ddpm | 噪声预测如何对应反向高斯均值，方差选择和ELBO有什么区别？ | DDPM v2§2/3及作者固定TensorFlow实现 | 双语全文、习题、图、候选 |
| ddim | 同一去噪预测如何改变采样随机性与步数，确定性为何仍有误差？ | DDIM v4§3/4及作者固定采样函数；DDPM对照 | 同上；不重复通用diffusion样章 |
| score-matching | 不知道配分函数和真实score时怎样训练，哪些边界不能丢？ | Hyvärinen2005定理1，Vincent2011§4.2 | 同上；空间score与参数梯度区分 |
| score-sde | 连续反向SDE与概率流ODE的漂移、密度和数值误差如何对应？ | Song等v2官方HTML§3/4.3/D.2，作者固定JAX实现 | 同上；精确score例不冒充神经训练 |

## 论文范围与版本

PDF/网页URL、哈希和真实访问时间见source-downloads-012d.json、page-downloads-012d.json、page-methods-012d.json；缓存/private/tmp/aiwiki-diffusion-012d，不把原文放进产品。搜索结果仅用于发现，没有采用搜索摘要中的性能数字。

- [Denoising Diffusion Probabilistic Models v2](https://arxiv.org/abs/2006.11239v2)，Jonathan Ho、Ajay Jain、Pieter Abbeel。首投2020-06-19，v2为2020-12-16；论文首页注明NeurIPS2020。核读§2前向边缘、§3.1固定噪声日程、§3.2式5–12与两种反向方差、Algorithm1/2、第3.3解码与末步无噪声说明、3.4简单目标式14及丢弃权重段。实际查看PDF第3、4页。layout文本部分公式空白异常，数学符号以已看的PDF页交叉核对。没有复现图像实验、采纳FID或声称读完全部附录。
- [Denoising Diffusion Implicit Models v4](https://arxiv.org/abs/2010.02502v4)，Jiaming Song、Chenlin Meng、Stefano Ermon。首投2020-10-06，所读v4为2022-10-05，ICLR2021；不是把2022修订说成首创日期。核读§3定理1及不共享时刻参数的最优解权重说明、§4.1式12与确定性/随机性、§4.2子序列采样。实际查看PDF第5页；注意其α是累计量。未核完整非马尔可夫变分证明、附录C.1或2022新增ODE证明，不把文中有条件论证改成共享有限网络的普遍等价。
- [Estimation of Non-Normalized Statistical Models by Score Matching](https://www.jmlr.org/papers/volume6/hyvarinen05a/hyvarinen05a.pdf)，Aapo Hyvärinen，JMLR6:695–709，首页注明2005-04发表。读物理第3页/印刷697的目标、定理1与脚注条件，附录A物理12页开头及13页部分分部积分。实际查看第3页，明确密度可微、平方可积及边界消失。没有声称核完整渐近定理/全部实验。
- [A Connection Between Score Matching and Denoising Autoencoders](https://www.iro.umontreal.ca/~vincentp/Publications/DenoisingScoreMatching_NeuralComp2011.pdf)，Pascal Vincent，Neural Computation23(7):1661–1674，2011-07。采用作者托管的期刊版，不混用2010技术报告。核物理6页§4.1平滑目标/正噪声条件与7页§4.2式4.3–4.5；实际查看第7页。4.3能量网络只见开头，未作为本组实现或完整审校主张；完整附录证明未核。
- [Score-Based Generative Modeling through Stochastic Differential Equations v2](https://arxiv.org/html/2011.13456v2)，Yang Song、Jascha Sohl-Dickstein、Diederik P. Kingma、Abhishek Kumar、Stefano Ermon、Ben Poole。首投2020-11-26，v2为2021-02-10，ICLR2021。PDF未通过现有有界PDF校验，原失败报告保留；OpenReview网页出现验证页，未越过验证。改读同版本官方HTML：§3.1–3.3式5–7、§4.3式13及同边缘解释，附录D.1开头Fokker–Planck推导部分、D.2式38–39。公式读取HTML中的TeX表示，没有声称看过该PDF或核完整矩阵扩散证明。实现只覆盖状态无关的标量扩散系数。作者博客亦已缓存作为后续线索，当前没有新增全文阅读或来源完成记录。

实际PDF视觉检查共5页：DDPM3/4、DDIM5、Hyvärinen3、Vincent7。缓存中额外生成的Vincent5页图片没有声称实际看过。下载不等于读取；网页没有被冒充PDF实看。

## 作者GitHub实现

固定身份与README/许可文件见github-sources-012d.json，路径来源与5个方法文件哈希见github-trees-012d.json、github-files-012d.json。只参考，无代码/模型/数据复制或上游执行。

- [hojonathanho/diffusion](https://github.com/hojonathanho/diffusion/tree/1e0dceb3b3495bbe19116a5e1b3596cd0706c543)，2020-06-22。读diffusion_tf/diffusion_utils.py77–91、121–140、153–194行：posterior方差及均值、零方差log裁切、噪声MSE、可选x0裁切、零索引末步不加噪声。这里只取得根README，没有识别根许可证，不声称具有可复用许可。本文独立高斯例不裁切x0、不等同作者图像设置。
- [ermongroup/ddim](https://github.com/ermongroup/ddim/tree/e8df66cf02e457719930748b5c26e37e3126dfdd)，2024-07-26。读functions/denoising.py1–64行：cumprod在头部补零β、下一个索引−1、generalized_steps中η与预测x0、单独ddpm_steps的x0裁切与beta方差。MIT全文已读；不把两个函数叫成同一种方差策略。后续提交时间与论文日期分别记录。
- [yang-song/score_sde](https://github.com/yang-song/score_sde/tree/0acb9e0ea3b8cccd935068cd9c657318fbc6ce4c)，2021-08-26，官方JAX实现。读sde_lib.py75–104行反向/ODE的1与.5系数、ODE扩散置零；losses.py86–124行随机时间/噪声/带std及likelihood权重；sampling.py184–198行负dt和sqrt(−dt)噪声。Apache2.0许可只读开头定义段、未全面审计。未核全部PC算法、网络架构或权重。

## 原创计算与下一步

[推导与范围](preflight-012d/derivations.md)对应四个程序。44项检查一次通过，含51个训练参数梯度、独立高斯完成平方/离散矩、噪声MSE与KL权重、DDIM端点与子步、score分部积分边界反例/DSM常数、反向时钟矩方程、ODE雅可比与似然符号、SDE采样统计及步长收敛。程序结果和检验范围须随正文完整翻译；最优去噪器仍有有限步误差、DDPM方差选择偏差、错误无噪声反向漂移都保留，不为好看的数字换模型或种子。

目前没有012d正文、插图、Source注册或冻结，不运行全站构建。下一步四题八篇完整双语，逐篇四组解释习题；共享高斯公式但各自解决不同问题，不能把这四个主题变成同一段解释的改标题副本。
