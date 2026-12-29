import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'finite-time-analysis-multiarmed-bandit',
  edition: 'Machine Learning, 2002',
  question: t(
    'When should you try the option with the worse average?',
    '平均表现较差的选项，什么时候值得再试？',
  ),
  baseline: t(
    'One cafe has served you twenty good lunches. A new one has only served you twice. Comparing averages treats both estimates as equally informative. A stochastic bandit makes the value of another observation part of the choice.',
    '一家餐馆已经给你做过二十顿不错的午餐，另一家新店只去过两次。只比平均分，相当于把两份估计当成同样可靠。随机多臂老虎机把再观察一次的价值也放进选择。',
  ),
  mechanism: t(
    'Pull each arm once. For round t, add an exploration bonus to each empirical mean. The bonus grows slowly with the log of time and shrinks as the arm’s count n rises. Choose the largest index. For stationary independent bounded rewards define gap Δᵢ as the best expected reward minus arm i’s mean. Regret sums the expected cost of pulling suboptimal arms.',
    '每个臂先拉一次。第 t 轮给各经验均值加探索奖励。奖励随时间的对数缓慢增长，随该臂次数 n 上升而收缩。选择指数最大的臂。对平稳、独立、有界的回报，将差距 Δᵢ 定义为最佳期望回报减去臂 i 的均值。遗憾累加拉次优臂的期望损失。',
  ),
  formula: String.raw`\begin{aligned}U_i(t)&=\bar X_i+\sqrt{2\ln(t)/n_i}\\\mathbb E R_T&=\sum_i\Delta_i\mathbb E N_i(T)\\&\le8\sum_{\Delta_i>0}\frac{\ln T}{\Delta_i}+\left(1+\frac{\pi^2}{3}\right)\sum_i\Delta_i\end{aligned}`,
  walk: t(
    'At t = 100, an arm with mean 0.7 from 60 pulls has index about 1.092. Another with mean 0.5 from ten pulls has index about 1.460. Despite its lower observed mean, the second gets priority between these two. The other 29 pulls can belong to other arms.',
    't = 100 时，一个臂拉了 60 次、均值 0.7，指数约 1.092。另一个拉了十次、均值 0.5，指数约 1.460。两者比较时，尽管后者观测均值更低，却有优先权。其余 29 次可分给别的臂。',
  ),
  experiment: t(
    'Theorem 1 gives the finite-time bound for UCB1 with rewards in [0,1]. Concentration bounds limit how often a sufficiently sampled inferior arm still looks preferable. The empirical section also examines UCB1-Tuned, which uses variance information. The same proof is not supplied for that modification.',
    '定理 1 对回报在 [0,1] 的 UCB1 给出有限时间界。集中不等式限制采样充分的次优臂仍显得更好时的出现次数。实验部分还考察了使用方差信息的 UCB1-Tuned。文中没有为该改动提供同样证明。',
  ),
  comparison: {
    kind: 'example',
    title: t('How fast does the exploration bonus fall?', '探索奖励缩得多快？'),
    metric: t('Bonus at round 100', '第 100 轮的奖励项'),
    unit: '',
    precision: 4,
    direction: 'neutral',
    rows: [
      [t('5 pulls', '5 次'), 1.3572],
      [t('10 pulls', '10 次'), 0.9597],
      [t('20 pulls', '20 次'), 0.6786],
      [t('40 pulls', '40 次'), 0.4799],
      [t('80 pulls', '80 次'), 0.3393],
    ],
    pair: [0, 4],
    at: t(
      'UCB1 formula with fixed t = 100. Each count is a separate scenario.',
      '固定 t = 100 的 UCB1 公式，各次数字段为独立情景。',
    ),
  },
  interpretation: t(
    'At a fixed round, quadrupling the count halves the bonus. An index above 1 is allowed. It is an optimistic ranking value even when the reward itself cannot exceed 1.',
    '固定轮次，次数变为四倍，奖励减半。指数可以超过 1。即便回报上限为 1，乐观排序值仍可更大。',
  ),
  caveat: t(
    'The bound worsens for very small positive gaps and may exceed a trivial bound at short horizons. If reward distributions change, past averages may no longer estimate the right means.',
    '正差距极小时界会变松，短期内甚至可能不如平凡界。若回报分布改变，旧平均值可能不再估计当前均值。',
  ),
  next: {
    title: 'Bandit based Monte-Carlo Planning',
    url: 'https://sites.ualberta.ca/~szepesva/papers/ecml06.pdf',
    guide: 'bandit-based-monte-carlo-planning',
    where: t(
      'Bandit-based Monte-Carlo Planning, UCT in Section 2',
      '基于老虎机的蒙特卡洛规划，第 2 节 UCT',
    ),
    lesson: t(
      'At a search node replace the global clock by parent visits and arm counts by child visits. The return distribution can now drift as deeper decisions improve, so the proof needs extra care.',
      '在搜索节点用父节点访问数替代全局时钟，用子节点访问数替代拉臂次数。深层决策改善时回报分布会漂移，因此证明需要额外处理。',
    ),
  },
  checks: [
    [
      t('Why try every arm once first?', '为什么先把每个臂试一遍？'),
      t(
        'An unseen arm has no empirical mean and the bonus divides by its count. Initialization supplies both a value and a positive denominator.',
        '没试过的臂没有经验均值，奖励还要除以次数。初始化同时提供取值和正分母。',
      ),
    ],
    [
      t(
        'Does logarithmic regret mean only a fixed number of errors?',
        '对数遗憾意味着错误次数固定吗？',
      ),
      t(
        'A logarithm still grows. For fixed positive gaps, the expected fraction of suboptimal pulls tends to zero even when their number grows.',
        '对数仍会增长。固定正差距时，次优拉取次数可以增加，而期望占比趋近零。',
      ),
    ],
  ],
  locations: t(
    'Figure 1 and Theorem 1 on p. 3, the pull-count bound on p. 4 and Sections 4–4.1.',
    '第 3 页图 1 与定理 1、第 4 页拉取次数上界和第 4–4.1 节。',
  ),
  model: trace(
    'proof',
    t('How long does a lower mean stay tempting?', '低均值的吸引力能维持多久？'),
    t('Observed pulls', '已拉次数'),
    t(
      'Hold t at 100 and the empirical mean at 0.5 for bounded real rewards. Compare independent count scenarios. The other arm’s example index is 1.092.',
      '固定 t 为 100，有界实数回报的经验均值为 0.5。比较不同计数情景。另一个示例臂的指数约为 1.092。',
    ),
    4,
    [1.0, 2.0, 5.0, 8.0, 10.0, 15.0, 20.0, 25.0, 26.0, 27.0, 30.0, 35.0, 39.0],
    {
      label: t('Squared bonus', '奖励平方'),
      tex: String.raw`2\ln(100)/@x`,
      compute: (x) => (2 * Math.log(100)) / x,
    },
    { label: t('Bonus', '奖励'), tex: String.raw`\sqrt{@a}`, compute: (_x, a) => Math.sqrt(a) },
    { label: t('UCB index', 'UCB 指数'), tex: String.raw`0.5+@b`, compute: (_x, _a, b) => 0.5 + b },
  ),
} satisfies Review;
