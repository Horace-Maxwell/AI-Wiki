import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'continuous-control-deep-reinforcement-learning',
  edition: 'ICLR 2016 · arXiv 1509.02971v6',
  question: t(
    'How can a controller choose among infinitely many steering angles?',
    '转向角有无穷多个，控制器怎么选？',
  ),
  baseline: t(
    'Choosing the best of four actions is a short loop. Finding the best combination of several continuous controls at every step is itself an optimization problem. Deep deterministic policy gradient (DDPG) trains an actor to propose a specific action and a critic to judge it.',
    '从四个动作里挑最佳值只要一个短循环。若每步都要找几个连续控制量的最佳组合，本身就是优化问题。深度确定性策略梯度（DDPG）训练行动者提出具体动作，评论家评估动作。',
  ),
  mechanism: t(
    'The actor μ maps a state to an action. The critic Q estimates discounted return. On replayed transitions use slowly updated target copies to form y for a continuing step. Fit the critic to y. To improve the actor, differentiate the critic with respect to its action input and propagate through μ. Add noise during data collection to explore.',
    '行动者 μ 将状态映射到动作，评论家 Q 估计折扣回报。对回放的非终止转移，用缓慢更新的目标副本构造 y。让评论家拟合 y。改进行动者时，先对评论家的动作输入求导，再沿 μ 反传。采集数据时另加噪声探索。',
  ),
  formula: String.raw`\begin{aligned}y&=r+\gamma Q'(s',\mu'(s'))\\\nabla_\theta J&\approx\mathbb E_s[(\partial_\theta\mu_\theta(s))^\top\nabla_a Q(s,a)|_{a=\mu_\theta(s)}]\\\theta'&\leftarrow(1-\tau)\theta'+\tau\theta\end{aligned}`,
  walk: t(
    'Suppose μθ = 2θ and Q(a) = −(a − 3)² at one fixed state. At θ = 1 the actor chooses 2. The critic slope there is 2 and the actor derivative is 2. A gradient ascent step of size 0.1 moves θ to 1.4 and the action to 2.8.',
    '设某个固定状态下 μθ = 2θ，Q(a) = −(a − 3)²。θ = 1 时行动者选 2。该处评论家斜率为 2，行动者导数也为 2。步长 0.1 的梯度上升让 θ 变为 1.4，动作变为 2.8。',
  ),
  experiment: t(
    'Table 1 reports averages and best runs over five replicas with up to 2.5 million training steps. Except for the racing task, scores are normalized so random behavior is 0 and the paper’s planner is 1. The control is the original DPG with replay and batch normalization. Pixel and low-dimensional inputs differ.',
    '表 1 对五次运行报告平均与最佳结果，训练最多 250 万步。赛车任务以外的分数将随机行为设为 0，论文中的规划器设为 1。对照是带回放与批归一化的原始 DPG。像素和低维输入也有区别。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How did the cheetah agent do on average?', '猎豹仿真中平均表现如何？'),
    metric: t('Normalized mean return', '归一化平均回报'),
    unit: '',
    precision: 3,
    direction: 'higher',
    rows: [
      [t('DPG control', 'DPG 对照'), -0.008],
      [t('DDPG · pixels', 'DDPG · 像素'), 0.457],
      [t('DDPG · low-dimensional', 'DDPG · 低维'), 0.903],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, cheetah row, average columns, random = 0 and planner = 1',
      '表 1，猎豹行，各平均列，随机为 0，规划器为 1',
    ),
  },
  interpretation: t(
    'The low-dimensional mean exceeds the control by 0.911. Its best run reaches 1.206, above the normalization reference. A score of 1 represents the chosen planner, so it is possible to exceed it.',
    '低维均值比对照高 0.911。最佳一次为 1.206，超过归一化参照。分数 1 代表选定的规划器，所以可能超过它。',
  ),
  caveat: t(
    'The actor can chase critic errors outside the replay distribution. Target smoothing slows feedback without guaranteeing stability. Simulation scores varied substantially across tasks and runs, particularly with pixel input.',
    '行动者可能追逐回放分布之外的评论家误差。目标平滑减慢反馈，却不保证稳定。不同任务和运行的仿真分数变化很大，像素输入尤其明显。',
  ),
  next: {
    title: 'Soft Actor-Critic',
    url: 'https://proceedings.mlr.press/v80/haarnoja18b/haarnoja18b.pdf',
    guide: 'soft-actor-critic',
    where: t(
      'Soft Actor-Critic, the entropy objective and policy update',
      '软行动者评论家，熵目标与策略更新',
    ),
    lesson: t(
      'Replace an actor that outputs one action with a distribution and include entropy in the objective. Compare deliberate stochasticity during optimization with noise added only for exploration.',
      '将只输出一个动作的行动者换成分布，并将熵纳入目标。比较优化中主动保留的随机性与仅用于探索的噪声。',
    ),
  },
  checks: [
    [
      t('What happens when τ equals one?', 'τ 等于一时会怎样？'),
      t(
        'The target copies the online weights at each update. The lag from averaging vanishes.',
        '每次更新目标都会复制在线权重。平均产生的滞后消失。',
      ),
    ],
    [
      t(
        'If Q has zero slope at the chosen action, does the actor know it is optimal?',
        '所选动作处 Q 的斜率为零，行动者就能确定最优吗？',
      ),
      t(
        'No. The critic may be inaccurate, flat or at a local extremum. A zero local derivative gives no global certificate.',
        '不能。评论家可能不准、平坦或处于局部极值。局部导数为零无法证明全局最优。',
      ),
    ],
  ],
  locations: t(
    'Deterministic policy gradient, target network update on p. 4, Algorithm 1 and Table 1 on p. 7.',
    '确定性策略梯度、第 4 页目标网络更新、算法 1 与第 7 页表 1。',
  ),
  model: trace(
    'system',
    t('How does an action derivative reach the actor?', '动作导数怎样传给行动者？'),
    t('Actor parameter θ', '行动者参数 θ'),
    t(
      'Use μθ = 2θ and Q(a) = −(a − 3)². Hold the critic fixed and compute the actor gradient for a single state. Positive values suggest increasing θ.',
      '取 μθ = 2θ、Q(a) = −(a − 3)²。固定评论家，计算单状态行动者梯度。正值表示可增大 θ。',
    ),
    4,
    [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5],
    { label: t('Action', '动作'), tex: String.raw`2\cdot @x`, compute: (x) => 2 * x },
    {
      label: t('Critic slope', '评论家斜率'),
      tex: String.raw`-2(@a-3)`,
      compute: (_x, a) => -2 * (a - 3),
    },
    {
      label: t('Actor gradient', '行动者梯度'),
      tex: String.raw`2\cdot @b`,
      compute: (_x, _a, b) => 2 * b,
    },
  ),
} satisfies Review;
