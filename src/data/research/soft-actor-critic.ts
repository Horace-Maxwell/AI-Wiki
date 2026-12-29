import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'soft-actor-critic',
  edition: 'ICML 2018',
  fullText: 'https://proceedings.mlr.press/v80/haarnoja18b/haarnoja18b.pdf',
  question: t(
    'Why would a controller deliberately keep a second choice alive?',
    '控制器为什么要有意留一个备选动作？',
  ),
  baseline: t(
    'Two actions have similar estimated returns. Picking the slightly higher number every time can commit the agent to a fragile choice. Soft Actor-Critic (SAC) gives a policy credit for entropy alongside reward. A distribution can then remain competitive even while it occasionally picks the lower-value action.',
    '两个动作的估计回报很接近。每次都挑略高的那个，可能把智能体锁在一个脆弱选择上。软行动者评论家（SAC）在奖励之外还奖励策略熵。因此偶尔选择较低价值动作的分布仍可有竞争力。',
  ),
  mechanism: t(
    'Write temperature α explicitly. A soft state value averages Q minus α times log action probability. The critic learns from a target value network and replayed data. The stochastic actor uses a differentiable transformation of noise to optimize its samples. This 2018 version trains a separate value network and uses the smaller of two critic estimates to reduce optimistic bias.',
    '将温度 α 显式写出。软状态价值平均 Q 减 α 倍动作对数概率。评论家从目标价值网络和回放数据学习。随机行动者用噪声的可微变换优化采样。这一 2018 版本单独训练价值网络，用两个评论家估计的较小值减轻乐观偏差。',
  ),
  formula: String.raw`\begin{aligned}V(s)&=\mathbb E_{a\sim\pi}[Q(s,a)-\alpha\log\pi(a\mid s)]\\y_Q&=r+\gamma V_{\bar\psi}(s')\\J_\pi&=\mathbb E[\alpha\log\pi(a\mid s)-\min_i Q_i(s,a)]\end{aligned}`,
  walk: t(
    'Consider a discrete analogy with Q values 2 and 1 and α = 1. Always taking the first action yields 2. A fair coin yields reward 1.5 plus entropy log 2, about 2.193 total. Maximizing the combined objective gives first-action probability about 0.731.',
    '用离散类比，两个 Q 值为 2 和 1，α = 1。总选第一项得到 2。公平硬币给出奖励 1.5 加熵 log 2，总计约 2.193。最大化组合目标得到首动作概率约 0.731。',
  ),
  experiment: t(
    'The paper compares continuous-control simulations. Figure 2 shows five trials of SAC and a deterministic variant on the rllab humanoid task. The stochastic method is more consistent there. Section 5.2 discusses reward scale and uses a target smoothing coefficient of 0.005 across tasks. The original formulation can absorb the entropy tradeoff into reward scaling.',
    '论文比较连续控制仿真。图 2 展示 SAC 与确定性变体在 rllab 人形任务的五次试验。随机方法在那里更稳定。第 5.2 节讨论奖励尺度，各任务的目标平滑系数都取 0.005。原写法可以把熵权衡吸收到奖励缩放中。',
  ),
  comparison: {
    kind: 'example',
    title: t('How often would the better action be chosen?', '较优动作会多常被选中？'),
    metric: t('Optimal first-action probability', '最优首动作概率'),
    unit: '%',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('α = 0.25', 'α = 0.25'), 98.2],
      [t('α = 0.5', 'α = 0.5'), 88.08],
      [t('α = 1', 'α = 1'), 73.11],
      [t('α = 2', 'α = 2'), 62.25],
      [t('α = 4', 'α = 4'), 56.22],
    ],
    pair: [0, 4],
    at: t(
      'Two-action teaching model with Q gap 1. Optimal probabilities proportional to exp(Q/α).',
      '两个动作的教学模型，Q 差为 1。最优概率与 exp(Q/α) 成正比。',
    ),
  },
  interpretation: t(
    'As α grows, the better action’s probability approaches one half. The chart solves a discrete choice analytically. The paper’s continuous policy learns a distribution numerically and may be evaluated using a deterministic action.',
    'α 增大，较优动作的概率接近一半。图中解析求解离散选择。论文的连续策略以数值方式学分布，评测时可以用确定动作。',
  ),
  caveat: t(
    'Changing the reward scale changes how much entropy matters. Performance depends on the task and distribution family. The reported simulations do not show that a stochastic deployment action is always preferable.',
    '改变奖励尺度会改变熵的重要性。表现取决于任务和分布族。所报仿真无法说明实际执行时总应使用随机动作。',
  ),
  next: {
    title: 'Continuous control with deep reinforcement learning',
    url: 'https://arxiv.org/pdf/1509.02971v6',
    guide: 'continuous-control-deep-reinforcement-learning',
    where: t(
      'DDPG, the deterministic policy gradient and exploration noise',
      'DDPG，确定性策略梯度与探索噪声',
    ),
    lesson: t(
      'DDPG can add noise when collecting transitions while optimizing one action per state. SAC puts the log probability of sampled actions directly into the optimization objective.',
      'DDPG 在采集转移时可以加噪，但每个状态优化一个动作。SAC 将采样动作的对数概率直接放入优化目标。',
    ),
  },
  checks: [
    [
      t(
        'At equal action values, which distribution maximizes the two-action objective?',
        '动作价值相同，什么分布使双动作目标最大？',
      ),
      t(
        'With positive entropy weight the reward term is constant, so equal probabilities maximize entropy.',
        '熵权重为正时奖励项固定，等概率让熵最大。',
      ),
    ],
    [
      t(
        'Why compare five training curves rather than only their mean?',
        '为什么还要看五条训练曲线，而非只看均值？',
      ),
      t(
        'Similar means can arise from consistent runs or a mixture of successes and failures. The spread exposes that difference.',
        '稳定的多次运行或有成有败的混合都可能给出相同均值。分散程度能揭示这种差别。',
      ),
    ],
  ],
  locations: t(
    'Soft policy iteration, Section 4 on the practical algorithm, Figures 2–3 and Section 5.2.',
    '软策略迭代、第 4 节的实际算法、图 2–3 与第 5.2 节。',
  ),
  model: trace(
    'experiment',
    t('Where does reward plus entropy peak?', '奖励加熵在哪里最高？'),
    t('First action share', '首动作概率'),
    t(
      'One action pays 2 and the other 1. Set α = 1 and vary the probability p of the first. Use natural logarithms and avoid the endpoints.',
      '两个动作回报分别为 2 和 1。取 α = 1，调第一个动作的概率 p。用自然对数，避开端点。',
    ),
    5,
    [0.01, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.731, 0.8, 0.9, 0.99],
    { label: t('Expected reward', '期望奖励'), tex: String.raw`1+@x`, compute: (x) => 1 + x },
    {
      label: t('Entropy', '熵'),
      tex: String.raw` -@x\ln(@x)-(1-@x)\ln(1-@x)`,
      compute: (x, _a) => -x * Math.log(x) - (1 - x) * Math.log(1 - x),
    },
    { label: t('Soft value', '软价值'), tex: String.raw`@a+@b`, compute: (_x, a, b) => a + b },
  ),
} satisfies Review;
