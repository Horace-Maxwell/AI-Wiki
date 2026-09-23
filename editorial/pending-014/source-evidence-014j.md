# 014j：DQN、经验回放、目标网络研究

2026-09-23；单 AI 作者查读。基线 `a36a97305bcce99f7b2d190e59ad0b05fc4df41d` 已核为私有远端准确提交，GitHub Actions 列表为空，不称 CI 通过。生产仍697题/1394正文。本记录不是正文或独立同行审校。

## 主题—资料—借鉴—缺口

| 主题 | 原始资料与实际范围 | 独立教学问题 / 未覆盖 |
|---|---|---|
| dqn | Mnih2013 v1，PDF1身份/摘要、3—5全文、6前2250字符（架构/训练）；Mnih2015，PDF1身份/摘要、6左栏全文及右栏评估段、7全文 | Q网络输出所有离散动作、只回归被执行动作；2013与2015版本分开。未核成绩表、未复现Atari。 |
| experience-replay | 两版上述回放段；Lin1992出版方身份/摘要；固定Spinning Up的ReplayBuffer类 | 容量、旧样本、抽样与分布。Lin全文获取失败，不能声称核读其具体算法/实验。 |
| target-networks | Mnih2015 PDF7；Spinning Up DDPG官方文档Q-learning小节及固定源码相关段 | 延迟目标、半梯度、硬复制/软平均的系数与时钟，不讲DDPG完整算法。 |

## 原论文与数学校正

- [2013 v1](https://arxiv.org/pdf/1312.5602v1)，元数据为2013-12-19、NIPS Deep Learning Workshop。PDF3用上一步参数定义目标，PDF5算法没有2015的独立网络初始化和每C步复制。不能因此说2013完全没有“冻结一次优化的目标”。PDF6为两卷积层16/32、全连接256；读到7游戏、训练1000万frames、batch32和百万frames回放。未核后续各游戏分数。
- [2015 Nature机构副本](https://web.stanford.edu/class/psych209/Readings/MnihEtAlHassibis15NatureControlDeepRL.pdf)：PDF6是三卷积层32/64/64、全连接512、49游戏分别训练网络，训练5000万frames、batch32、百万frames回放；训练奖励裁剪、生命数作训练结束信号，不能泛化为任意MDP的终止定义。右栏读到30次、每次最多5分钟、epsilon0.05、随机no-op起点；分数表和扩展表未核，不刊性能排序。PDF7给目标网络复制与误差裁剪；演示的半平方损失/SGD必须标成教学简化。
- 直接实看三张源页：2013 PDF3、5；2015 PDF7。两版把`(target-Q) grad Q`标成平方损失梯度的写法省掉了负号/因子，正文自行推导半平方损失的梯度`(Q-target) grad Q`，SGD减它。2015 PDF7第一组式子写成“条件均值误差=样本误差+方差”，由全方差分解应为减方差；不照抄。固定目标下，样本半平方误差与条件均值半平方误差相差与在线参数无关的半个条件方差。
- 回放打散索引，不让环境生成的有限数据突然成为新的独立观测。固定缓存下有放回索引可条件独立，同一条记录仍可重复；不把原文稳定性措辞升级为非线性控制的一般收敛定理。
- 2015说明“每C updates”，伪代码“每C steps”；教学实现必须明确按梯度更新计数，不能无条件互换环境frame、决策步、梯度步。

## 官方工程说明与GitHub

[Farama文章](https://farama.org/Gymnasium-Terminated-Truncated-Step-API)，2023-10-27，读全文（版本/动机/备选/API/理论）。采集时间限制与任务终止分开，只有后者抑制自举；本来就有限时域的任务应将剩余时间纳入状态。不可将“任何时间限制都自举”写成规则。

[Spinning Up DDPG说明](https://spinningup.openai.com/en/latest/algorithms/ddpg.html)，读Q-learning小节至target loss，未核完整actor推导与基准。固定GitHub提交`038665d62d569055401d91856abb287263096178`（2020-02-07），从API按截点前提交查询取得。读完整短readme.md、MIT LICENSE（2018 OpenAI）；源码`spinup/algos/pytorch/ddpg/ddpg.py`读取1—52、145—230、255—280：FIFO数组、有效size、有放回整数索引、deepcopy、目标requires_grad=False、no_grad、Polyak更新。其旧API按episode长度覆盖done，终止恰逢长度限制时存在歧义；教学代码显式保留terminated与truncated，不复制这个启发式。没有运行或复制上游代码，借鉴独立小实现和可检查更新顺序。

## 无法核读的资料

[Lin1992出版页](https://link.springer.com/article/10.1007/BF00992699)身份/摘要明确1992年5月、Machine Learning8:293–321，以及研究experience replay、模型规划和教学的扩展。这里只能支持早期脉络，不支持其采样协议或胜率。两个阿尔伯塔旧链接404；出版方PDF返回非PDF；incompleteideas副本TLS证书失败；AAAI1991 PDF403。失败记录在research-inputs-014j。未绕过订阅或关闭证书验证。

原始PDF、网页和源码只在临时缓存用于核对，不上传有版权全文或图片；仓库存URL、版本、SHA和原创研究笔记。下载成功不等于通读。后续稿件至少引用两项实际支持其论点的来源，并在来源旁保留这些限制。

## 程序与稿件待办

三题仍待完整中英正文、四组解释练习/题、真实MDX/双语核对、原创计算图、候选隔离及出版。原型必须检验：非线性网络解析/有限差分梯度；终止屏蔽且截断自举；环形有效区间及抽样协议；目标不共享内存、复制/平均时机。演示环境和种子结果仅说明本例，不冒充原论文复现。
