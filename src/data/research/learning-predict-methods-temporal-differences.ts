import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'learning-predict-methods-temporal-differences',
  edition: 'Machine Learning, 1988',
  question: t(
    'Can a forecast teach an earlier forecast before the answer arrives?',
    '答案还没来，后一次预测能教前一次预测吗？',
  ),
  baseline: t(
    'You predict a train will arrive on time with probability 0.4. At the next station your estimate rises to 0.6. That change is already evidence about the earlier prediction. Temporal-difference (TD) learning uses successive predictions to update a value before the final outcome arrives.',
    '你估计列车准点概率为 0.4。到了下一站，估计升到 0.6。这次变化已经能为之前的预测提供线索。时间差分（TD）学习用前后预测之差，在最终结果揭晓前更新价值。',
  ),
  mechanism: t(
    'In an episodic outcome-only task predict the terminal result from each state. For a nonterminal transition compare the next prediction with the current one. At the end substitute the observed result. In modern online notation an eligibility trace e accumulates past prediction gradients with decay λ. The simplest tabular TD(0) updates just the visited state.',
    '在只有终局结果的分回合任务中，从各状态预测最终结果。非终止转移比较下一预测和当前预测，结束时换成观测结果。用现代在线记号，资格迹 e 以 λ 衰减累积过去的预测梯度。最简单的表格 TD(0) 只更新刚访问的状态。',
  ),
  formula: String.raw`\begin{aligned}\delta_t&=V_w(s_{t+1})-V_w(s_t),\quad V(s_T)=z\\e_t&=\lambda e_{t-1}+\nabla_w V_w(s_t)\\w&\leftarrow w+\alpha\delta_t e_t\end{aligned}`,
  walk: t(
    'For estimates 0.4 and 0.6 the difference is 0.2. With step size 0.1 and trace 1, update the earlier table entry to 0.42. If a different state has trace 0.5 its entry receives only 0.01 from this same difference.',
    '估计为 0.4 和 0.6 时差值为 0.2。步长 0.1、资格迹为 1，先前的表项更新到 0.42。另一个状态若资格迹为 0.5，同一差值只让它增加 0.01。',
  ),
  experiment: t(
    'Section 3.2 starts a fair walk at D between terminal states A and G. Reaching G pays 1 and reaching A pays 0. The authors average over 100 training sets of ten sequences. Replaying a set until convergence and seeing it only once give different comparisons. For a single pass the best λ is near 0.3.',
    '第 3.2 节的等概率随机游走从 D 出发，终点是 A 和 G。抵达 G 得 1，抵达 A 得 0。作者在 100 份各含十条序列的训练集上取平均。反复训练到收敛与只看一遍的结果不同。单遍时最好的 λ 在 0.3 附近。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'What should a perfect predictor output on the walk?',
      '这段游走的完美预测应该是多少？',
    ),
    metric: t('Chance of reaching G first', '先到 G 的概率'),
    unit: '',
    precision: 4,
    direction: 'neutral',
    rows: [
      [t('B', 'B'), 0.1667],
      [t('C', 'C'), 0.3333],
      [t('D', 'D'), 0.5],
      [t('E', 'E'), 0.6667],
      [t('F', 'F'), 0.8333],
    ],
    pair: [0, 4],
    at: t(
      'Fair walk of Section 3.2, exact interior probabilities i/6 rounded to four decimals',
      '第 3.2 节等概率游走，内部状态精确概率 i/6，保留四位小数',
    ),
  },
  interpretation: t(
    'Every interior value equals the average of its two neighbors. The straight ramp from 0 to 1 satisfies this relation and the endpoints. These are prediction targets, distinct from the average errors in Figures 3 and 4.',
    '每个内部值等于相邻两值的平均。从 0 到 1 的直线同时满足此关系和端点。这些是预测目标，与图 3 和图 4 的平均误差不同。',
  ),
  caveat: t(
    'A next estimate can itself be poor. The paper’s convergence analysis in Section 4 has specific Markov and representation assumptions. A finite random walk cannot settle the best trace length for a large nonlinear model.',
    '下一次估计本身可能很差。第 4 节的收敛分析有特定马尔可夫和表示假设。有限随机游走无法决定大型非线性模型的最佳迹长度。',
  ),
  next: {
    title: 'Q-learning',
    url: 'https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf',
    guide: 'q-learning',
    where: t('Q-learning, the update for state–action pairs', 'Q 学习，状态动作对更新'),
    lesson: t(
      'TD prediction estimates outcomes along a process. Q-learning adds actions and a maximization at the successor. Compare which next prediction becomes the target.',
      'TD 预测沿给定过程估计结果。Q 学习引入动作，并在后继状态取最大。可以比较两者分别把哪项后续预测当目标。',
    ),
  },
  checks: [
    [
      t(
        'At a terminal transition with outcome zero, what becomes the target?',
        '终止转移结果为零时，目标是什么？',
      ),
      t(
        'The observed zero. A current value of 0.4 therefore gives a TD error of −0.4.',
        '用观测到的零。因此当前价值 0.4 对应的 TD 误差是 −0.4。',
      ),
    ],
    [
      t(
        'Why can λ = 1 connect a sequence of differences to the final outcome?',
        'λ = 1 为什么能把一串差值连到终局结果？',
      ),
      t(
        'With predictions held fixed across the episode, adding successive differences cancels intermediate terms and leaves the final outcome minus the initial value.',
        '若回合内预测保持固定，连续差值相加时中间项抵消，只剩终局结果减初始值。',
      ),
    ],
  ],
  locations: t(
    'Section 3.2, Figures 2–4 on pp. 11–13, single-pass discussion on p. 14 and Section 4.',
    '第 3.2 节、第 11–13 页图 2–4、第 14 页单遍讨论和第 4 节。',
  ),
  model: trace(
    'experiment',
    t('How far does one new prediction move the old one?', '一次新预测能推动旧估计走多远？'),
    t('Next forecast', '下次预测'),
    t(
      'Current table value 0.4, learning rate 0.1 and trace 1. Vary the next prediction in an undiscounted walk with no intermediate reward.',
      '当前表值 0.4，学习率 0.1，资格迹 1。在无折扣、无中间奖励的游走中改变下次预测。',
    ),
    6,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    { label: t('TD error', '时间差分误差'), tex: String.raw`@x-0.4`, compute: (x) => x - 0.4 },
    { label: t('Correction', '修正量'), tex: String.raw`0.1\cdot @a`, compute: (_x, a) => 0.1 * a },
    {
      label: t('Updated forecast', '更新后预测'),
      tex: String.raw`0.4+@b`,
      compute: (_x, _a, b) => 0.4 + b,
    },
  ),
} satisfies Review;
