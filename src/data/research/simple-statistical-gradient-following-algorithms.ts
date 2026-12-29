import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'simple-statistical-gradient-following-algorithms',
  edition: 'Machine Learning, 1992',
  fullText: 'https://people.cs.umass.edu/~barto/courses/cs687/williams92simple.pdf',
  question: t(
    'How can a sampled choice teach a model without a correct answer label?',
    '只有一次选择和回报，没有标准答案，模型怎么学？',
  ),
  baseline: t(
    'Choose between two routes and observe a travel reward for the chosen one. You never see the reward of the alternative on that trip. REINFORCE asks how a small parameter change would affect the probability of the action that was actually sampled.',
    '从两条路线中选一条，拿到这次出行的回报。另一条路线这次的回报并不可见。REINFORCE 问的是，参数略变会怎样影响实际抽中动作的概率。',
  ),
  mechanism: t(
    'For a differentiable stochastic policy π, write expected reward J as a sum over actions. Use the identity that the derivative of a positive probability equals the probability times its log derivative. A baseline b independent of the sampled action given the state contributes zero in expectation. For a terminal episode reward, sum log derivatives over the choices.',
    '对可微随机策略 π，将期望回报 J 写成对动作求和。利用正概率的导数等于该概率乘其对数导数。给定状态时与抽中动作独立的基线 b，期望贡献为零。若只有终局回报，就对各次选择的对数导数求和。',
  ),
  formula: String.raw`\begin{aligned}\nabla_\theta J&=\mathbb E[(R-b)\nabla_\theta\log\pi_\theta(A\mid s)]\\\mathbb E[\nabla\log\pi(A\mid s)]&=\nabla\sum_a\pi(a\mid s)=0\\p&=\sigma(\theta),\quad\partial_\theta\log\pi(A)=A-p\end{aligned}`,
  walk: t(
    'Let action one pay 3 and action zero pay 1. At p = 0.25 with baseline 1, sampling one gives an update signal of 2 × 0.75 = 1.5. Sampling zero gives 0. Weighting by their probabilities yields 0.375. This equals the derivative of 1 + 2p with respect to the logit θ.',
    '动作一回报 3，动作零回报 1。p = 0.25、基线为 1 时，抽到一给出的更新信号是 2 × 0.75 = 1.5。抽到零给 0。按概率加权得到 0.375，正好是 1 + 2p 对分数 θ 的导数。',
  ),
  experiment: t(
    'Theorem 1 considers an immediate reward with nonnegative learning factors and the stated conditional independence restriction. The expected update has nonnegative inner product with the expected reward gradient. Theorem 2 extends the argument to episodic reinforcement. A common scalar step recovers the gradient direction in the displayed example.',
    '定理 1 研究即时奖励，要求学习因子非负并满足所列条件独立限制。期望更新与期望回报梯度的内积非负。定理 2 将论证扩展到分回合强化。在所示例子里，统一的标量步长还原梯度方向。',
  ),
  comparison: {
    kind: 'example',
    title: t('Where is the expected logit update largest?', '期望分数更新在哪里最大？'),
    metric: t('Expected gradient before step size', '乘步长前的期望梯度'),
    unit: '',
    precision: 3,
    direction: 'neutral',
    rows: [
      [t('p = 0.1', 'p = 0.1'), 0.18],
      [t('p = 0.25', 'p = 0.25'), 0.375],
      [t('p = 0.5', 'p = 0.5'), 0.5],
      [t('p = 0.75', 'p = 0.75'), 0.375],
      [t('p = 0.9', 'p = 0.9'), 0.18],
    ],
    pair: [0, 4],
    at: t(
      'Two-action policy with reward gap 2, using 2p(1 − p)',
      '两个动作回报差为 2，按 2p(1 − p) 计算',
    ),
  },
  interpretation: t(
    'The gradient is largest at p = 0.5. A policy almost certain of either action has a smaller derivative with respect to its logit. The expected gradient stays unchanged across valid baselines even when individual updates vary.',
    'p = 0.5 时梯度最大。策略对任一动作接近确信时，对其分数的导数较小。有效基线改变单次更新，却不改变期望梯度。',
  ),
  caveat: t(
    'A single sampled update can point downhill. The expectation does not ensure that a large finite step improves reward or that the policy finds a global optimum. Long episodes can have high variance.',
    '一次抽样更新可能指向下坡。期望结论不能保证有限大步提高回报或策略找到全局最优。长回合还可能方差很高。',
  ),
  next: {
    title: 'Proximal Policy Optimization Algorithms',
    url: 'https://arxiv.org/pdf/1707.06347v2',
    guide: 'proximal-policy-optimization-algorithms',
    where: t(
      'Proximal Policy Optimization, clipped surrogate objective',
      '近端策略优化，裁剪代理目标',
    ),
    lesson: t(
      'Compare a score-function update on current samples with a probability ratio between new and old policies. The latter addresses how far repeated optimization moves from the sampling policy.',
      '将当前样本的对数概率梯度更新与新旧策略的概率比对照。后者关注反复优化会离采样策略多远。',
    ),
  },
  checks: [
    [
      t('Why not set b equal to the observed reward every time?', '何不每次都把 b 设为观测回报？'),
      t(
        'That would erase the signal. The reward generally depends on the action, breaking the condition used to cancel the baseline term.',
        '信号会归零。回报通常依赖动作，破坏基线项得以抵消的条件。',
      ),
    ],
    [
      t('Is a baseline required for the identity?', '这个恒等式必须有基线吗？'),
      t(
        'Zero is valid. A suitable baseline can reduce variability while preserving the expectation.',
        '取零就有效。合适的基线能在保持期望的同时降低波动。',
      ),
    ],
  ],
  locations: t(
    'Definition of REINFORCE and Theorem 1 on PDF p. 5, Theorem 2 on p. 8 and Section 9.',
    'PDF 第 5 页 REINFORCE 定义与定理 1、第 8 页定理 2 和第 9 节。',
  ),
  model: trace(
    'proof',
    t('How does a baseline change a single update?', '基线怎样改变一次更新？'),
    t('Baseline b', '基线 b'),
    t(
      'The sampled action is one, its reward is 3 and its probability is 0.25. Use logit derivative 0.75. The baseline is chosen before sampling and the step size is 0.1.',
      '已抽动作是一，回报 3，概率 0.25。分数导数取 0.75。基线在抽样前选定，步长为 0.1。',
    ),
    3,
    [-1.0, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0],
    { label: t('Reward offset', '回报差'), tex: String.raw`3-@x`, compute: (x) => 3 - x },
    {
      label: t('Sample gradient', '样本梯度'),
      tex: String.raw`0.75\cdot @a`,
      compute: (_x, a) => 0.75 * a,
    },
    {
      label: t('Logit update', '分数更新'),
      tex: String.raw`0.1\cdot @b`,
      compute: (_x, _a, b) => 0.1 * b,
    },
  ),
} satisfies Review;
