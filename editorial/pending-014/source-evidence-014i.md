# 014i：探索与老虎机五题研究记录

2026-09-23；事实截点2026-09-04。本组是014i总规划的前五题，后三题DQN/经验回放/目标网络留014j。生产仍692题/1384篇，不因研究或程序增加计数。单AI作者核读，非独立人工审校。原始PDF只在本地研究缓存，不进入仓库；cache-manifest只证明下载/提取，以下范围才是实际读取。

## 来源与真实范围

- `rl-draft-2015`：保留已出版Source对象。此次读物理PDF45—48、50—52、55—56、60—61：反馈协议、样本均值/epsilon、增量均值、非平稳加权、UCB、情境映射。PDF60前半梯度带部分虽显示，不作为本组论证；PDF56图只读提取说明，未实看。旧书“更一般RL没有实用UCB方法”是该工作稿当时表述，不能推广到本百科截点。每题新sourceLocators须记录此次页码。
- Auer、Cesa-Bianchi、Fischer，2002，*Finite-time Analysis of the Multiarmed Bandit Problem*，Machine Learning47:235—256；作者机构副本`https://homes.di.unimi.it/cesa-bianchi/Pubblicazioni/ml-02.pdf`。读PDF1—3、8—9的Fact1与Theorem1证明；PDF9后半Theorem3开头显示但不当完整证明。实看PDF3定理与图1。各臂内部和跨臂独立、固定分布、[0,1]奖励；UCB1先每臂一次，后按已完成总拉取数n计算sqrt(2ln(n)/N_a)。预印版本提及1998会议，但未另外核那版，不写成同一出版时间。原定理期望遗憾上界为8ln(T)乘正gap倒数和，再加(1+pi²/3)乘gap和。证明通过所有可能样本计数的并集处理自适应选臂，不能只把随机N代进固定样本Hoeffding就声称同时置信。
- Russo等，*A Tutorial on Thompson Sampling*，读取明确`https://arxiv.org/pdf/1707.02038v3`，版本2020-07-14；首页和arXiv元数据注明期刊2018、初稿2017-07-07。Source以2020版本标记，不冒充2018版字节。读PDF1、13—16：独立Beta先验、Bernoulli反馈、仅被选臂更新、后验采样参数而非奖励、概率匹配、实验条件。图3.1只读图说/正文，未实看或复现其10000运行实验；文章用原创不同参数小实验。没有核整本教程、理论章节或断言任意先验均最优。
- Silver，2015课Lecture9，作者教学页确认课程年份；PDF上传目录2025不当年份。读PDF1、3—20、22、24—25、28、30、33；另显示21/23/26—27/29/31—32，但其中图像和相关算法不作为本组证据。用于探索分类、收益/遗憾、epsilon、UCB直觉与概率匹配。**实看PDF20，底部定理确实写成sum gap且lim表达不规范，与Auer定理1冲突；只借上部算法，理论采用Auer原文。** PDF9“永远探索就线性遗憾”按固定正探索比例解释，不能涵盖次数无穷但比例趋零。PDF25“达到Lai–Robbins下界”缺条件，不作为通用保证。PDF28/30的alpha/beta计失败/成功，与Russo的成功/失败顺序相反；本组统一Russo约定，不能混用。作者教学页CC-BY-NC4.0另有第三方例外，全部仅链接，不复制讲义/图。
- Li、Chu、Langford、Schapire，WWW2010，*A Contextual-Bandit Approach to Personalized News Article Recommendation*，作者副本`https://www.schapire.net/papers/www10.pdf`。读PDF1的元数据/摘要，PDF2§2.1、PDF3§3.1完整，实看PDF4Algorithm1与§4开头；再读PDF5§4完整含Algorithm3、Theorem1与归纳证明。PDF4混合模型图虽显示，不作为实现或复现证据。PDF5§5.1背景显示，未读余下实验/表格，不采用摘要12.5%作为已核基准结论。LinUCB采用disjoint ridge、仅选臂更新；alpha是教学调参，不能把原文简化常数当任何自适应过程的置信保证。Replay证明要求独立同分布事件、均匀日志、独立算法随机化与固定接受数T；非均匀日志直接取匹配平均会偏。有限流耗尽须报告，不能静默称达到T。

## 来源—主题—借鉴点—缺口

| 主题 | 来源 | 讲解/检验 | 限制 |
|---|---|---|---|
| exploration-exploitation | 旧书46—48/50/55；Silver3—13、24—25；Auer2 | 单次锁定与多种子、固定epsilon下界、信息可能有用但不总值得买 | 递减epsilon算法完整证明未核，不保证任意递减速度有对数遗憾 |
| multi-armed-bandits | 旧书45—48/51—52；Auer1—3；Silver6—8 | 只观察所选奖励、计数、增量均值、路径伪遗憾和观测基准差分开 | 不泛化到对抗/漂移奖励；已知均值只给评估器 |
| ucb | Auer1—3/8—9；旧书55—56；Silver17—20 | 未拉臂、全局时钟、置信半径、gap分母、样本次数并集证明 | 源讲义错误已核；无需复制原图；不会以有限实验证明定理 |
| thompson-sampling | Russo v3 PDF13—16；Silver24—25 | Beta后验、参数样本、概率匹配、相同均值不同不确定性 | 不实现通用贝叶斯RL，不宣称后验正确或有限时域Bayes最优 |
| contextual-bandits | 旧书60—61；Li§2.1/3.1/4；Silver33 | 情境依赖最优、disjoint LinUCB、选中臂更新、均匀日志replay | 不把在线环境变迁当i.i.d.离线条件；不实现hybrid LinUCB或原基准 |

## GitHub与复用

`iosband/ts_tutorial`固定`f28d3bbe88b16a2e61faab9ffe4ae7387880b16a`（2020-08-12），完整读README和MIT LICENSE（2020 Ian Osband）。借鉴agent/environment/experiment职责分离、固定seed与多seed sweep、缩小实验不能称完整论文复现。未读/运行notebook、base库或其他代码，未复制其程序或图。缓存路径、字节哈希和版本在research-inputs-014i/github.json。

## 原创实现安排

采用不同于论文实验的合成Bernoulli概率，反馈接口只返回所选奖励；每臂独立随机流，算法动作随机流独立。已知概率仅在环境/评估器，不传给决策器。蒙特卡洛结果列种子数、时域、均值及跨运行标准误，不把标准误当确定性误差界。

五程序分别演示：epsilon策略与噪声锁定；反馈协议/收益分解；UCB逐步分解与原定理界；Beta采样与后验概率；二维disjoint LinUCB及均匀日志固定接受数replay。每题各自完整，可复用已审的原创小片段，不导入其他文章程序。下一步契约/程序→实际算例与边界→正文与逐篇审校，不能从研究直接标checked。
