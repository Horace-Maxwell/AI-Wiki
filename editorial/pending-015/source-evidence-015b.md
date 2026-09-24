# 015b：策略梯度、优势估计与信任域研究

2026-09-23（下载日志使用UTC，部分为09-24）；基线86862108777274d096566b09b786b4026cb88f51。生产仍704题/1408篇。单AI作者限范围核读；不是独立专家审校或基准复现。事实截点2026-09-04。PDF和上游源码仅临时缓存，仓库保留版本、哈希、读取范围与原创检验，不分发原文或原图。

## 主题、依据与教学任务

| 主题 | 实际依据 | 本篇独立任务 |
|---|---|---|
| policy-gradients | Sutton等1999；Spinning Up策略梯度推导 | 从轨迹概率求导，区分折扣目标、访问分布与时间权重；穷举小环境和有限差分。 |
| reinforce | Williams1992；Sutton等1999；Spinning Up推导 | 完整回合采样、reward-to-go、动作无关基线与方差；真实采样训练和失败种子。 |
| actor-critic | Konda/Tsitsiklis1999；Sutton等1999；GAE | 演员和评论家的不同目标、TD误差与自举；玩具实现不继承两时间尺度收敛定理。 |
| advantage-estimation | GAE v6；Spinning Up PPO缓冲区 | 有限片段的反向递推、终止/截断、偏差与方差条件；精确手算和边界反例。 |
| trpo | TRPO2015；Spinning Up TRPO文档和TF1实现 | 代理目标、old||new KL、Fisher、共轭梯度、回溯；平均约束与逐状态保证不同。 |
| ppo | PPO2017v2；Spinning Up PPO文档和PyTorch实现 | 优势正负对应的剪切分支、冻结旧策略、多轮更新；剪切不是概率比硬约束。 |

## 六篇论文的真实读取范围

1. [Policy Gradient Methods with Function Approximation](https://papers.nips.cc/paper/1713-policy-gradient-methods-for-reinforcement-learning-with-function-approximation.pdf)，Sutton、McAllester、Singh、Mansour，NIPS1999卷12。PDF1只核身份；PDF2—4全文核读，3/4实际查看图像。PDF3区分平稳平均回报与起始状态折扣目标，其折扣访问量未归一化；定理没有显式求访问分布导数，不表示状态访问不随策略变化。PDF4兼容函数近似还要求加权残差正交与导数兼容两项条件，不能据此宣称任意神经评论家无偏。未核后续证明/实验。
2. [Actor-Critic Algorithms](https://papers.neurips.cc/paper_files/paper/1999/file/6449f44a102fde848669bdd9eb6b76fa-Paper.pdf)，Vijay R. Konda、John N. Tsitsiklis，NIPS1999。PDF1—5全文核读，5实看。有限状态动作、平滑策略和不可约非周期链，平均成本最小化、差分Q、包含score特征的线性评论家；演员较慢的两时间尺度更新。PDF5读到TD迹/演员递推及收敛讨论开头，未读6—7的完整条件/证明。玩具有限回合、常步长程序不冒充该定理实现，也不把驻点改称全局最优。
3. [Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning](https://doi.org/10.1007/BF00992696)，Ronald J. Williams，Machine Learning 8:229—256，1992年5月。出版社元数据已读；出版社PDF下载失败，保留cache-initial.json。实际读取[原文镜像](https://gwern.net/doc/reinforcement-learning/model-free/1992-williams.pdf)：PDF1身份、4—7全文，PDF6（刊页234）实看。基线在给定权重及输入后须与当前单元输出条件独立；共同标量步长时的期望梯度关系与单次更新改善不同。PDF7给出Bernoulli-logistic score。未读延迟奖励完整章节、附录或复现实验。作者主页只发现链接，打开403，不算正文核读。
4. [GAE](https://arxiv.org/pdf/1506.02438v6)，Schulman、Moritz、Levine、Jordan、Abbeel。初稿2015-06-08，选定v6为2018-10-20；页眉ICLR2016不等于所选文件版本日期。PDF1—5全文，5实看；未读后续成绩表及附录。原问题为未折扣回报，gamma作方差/偏差参数；式6的g_gamma不能直接等同常规折扣起始目标的无外层gamma^t梯度。gamma-just是score加权期望条件，不是每个条件优势值都无偏。精确V是常见充分条件，错误V一般可能偏，但不是所有反例必偏。lambda=1的有限片段仍保留端点bootstrap，不能靠把无限加权式中的1-lambda置零求值。
5. [TRPO](https://proceedings.mlr.press/v37/schulman15.pdf)，Schulman、Levine、Moritz、Jordan、Abbeel（按PDF作者顺序）。[出版社](https://proceedings.mlr.press/v37/schulman15.html)核实32nd ICML2015、PMLR37:1889—1897；PDF页脚31st有误，不照抄。PDF1—6全文核读，2/3/6补读过被截断部分，3/4实看。原文成本最小化，教学回报最大化须统一变号。性能差分用新策略访问分布，局部代理用旧分布；最大状态KL理论界不等于实际平均KL约束。论文KL为old||new。PDF5包含解析KL Hessian、CG及回溯，6读自然梯度联系；未核7—9成绩表或另附证明。
6. [PPO](https://arxiv.org/pdf/1707.06347v2)，Schulman、Wolski、Dhariwal、Radford、Klimov。初稿2017-07-20，v2为2017-08-28。PDF1—5全文，3/5实看。式7是未剪切代理的下界，不是任意真实回报下界。正优势截上升方向，负优势截下降方向；坏方向继续受罚，不直接限制实际概率比。旧log-prob和优势在同轮多次优化中固定。KL惩罚变体与PPO-Clip分开；共享价值损失/熵项是可选组合。PDF5式10末奖励及式11末残差的指数实际印为T-t+1；按序列下标T-1应为T-t-1，bootstrap指数T-t不变。已看原页并独立有限求和核算，不是仅凭OCR判错。未核第6节后续结果表或复现榜单。

## 固定GitHub参考与差异

openai/spinningup固定提交`038665d62d569055401d91856abb287263096178`（2020-02-07，API身份存档）。MIT LICENSE全21行、README全31行已读；README项目引用年份2018与提交日期分开。只借鉴解释组织和边界检查，不运行或复制上游代码。

| 文件 | 实际读行号（包含端点） |
|---|---|
| docs/spinningup/rl_intro3.rst | 1—124、277—344、389—461 |
| docs/algorithms/vpg.rst | 1—100 |
| docs/algorithms/trpo.rst | 1—134 |
| docs/algorithms/ppo.rst | 1—139 |
| spinup/algos/pytorch/ppo/ppo.py | 1—86、224—289、302—328 |
| spinup/algos/pytorch/trpo/trpo.py | 全部，仅NotImplementedError桩 |
| spinup/algos/tf1/trpo/trpo.py | 1—96、165—328 |
| spinup/algos/tf1/trpo/core.py | 全161逻辑行 |

VPG源码虽已缓存，未核读；不计实读。其文档明确实际实现用折扣优势搭配未折扣形式的梯度，教学需单独交代目标近似。PPO buffer将末值append再做逆向折扣和；z-score没有零标准差保护。policy loss未加入熵，熵仅记录。KL用mean(logp_old-logp)估计，可在有限批次为负；阈值在下一次梯度步前检测且不回滚前次超限，所以不是硬约束。旧Gym done/time启发式可能把同时结束的真终止当bootstrap；原创程序采用显式terminated/truncated。

TRPO TF1使用HVP+damping、CG、old参数起点的回溯，失败恢复旧参数。固定循环CG有零残差除零边界；原创实现另作保护。KL方向值得注明：文档用new||old，core中分类分布调用实际old||new，Gaussian调用实际new||old（带EPS）；局部二阶Fisher相同不代表远处值相同。教学统一论文old||new并以非对称例检验。未核其完整运行环境、未执行上游框架。

## 已执行的原创有限检验

见research-probes-015b.py及实际stdout：七组标准库算术，分数可精确时用Fraction。两决策折扣梯度正确为(1/4,9/40)，漏外层折扣变(1/4,1/4)。Bernoulli p=4/5时，零基线、V基线及最优标量基线均保持均值4/25，但方差分别4/625、36/625、0，说明V基线并非处处最优。单步终止的错误V仍仅是动作无关基线，不必使score期望有偏。

有限GAE的逆递推与显式和一致；lambda=1端点展开确认末项指数。稀有状态权重.001时平均KL=.001614小于.01，最大状态KL=1.614仍很大。两KL方向不等但原点logit曲率同为.16。PPO三概率比、正负零优势分支精确核算；一次大步产生ratio=1.9866>1.2，明确反驳硬剪切说法。

这些是研究算术，不是六个完整教学程序、候选审校或正文。下一步完成原型、边界测试、12篇双语及四组解释习题/题，再进行图文和正式出版。
