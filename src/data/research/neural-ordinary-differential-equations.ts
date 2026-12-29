import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-ordinary-differential-equations',
  edition: 'NeurIPS 2018 · arXiv 1806.07366v5',
  question: t(
    'What if a network learned the direction of motion instead of a list of layers?',
    '如果网络学习运动方向，而非一串层，会怎样？',
  ),
  baseline: t(
    'A residual block takes a state and adds a correction. Shrink the step and imagine a continuous path through hidden states. Neural ordinary differential equations (ODEs) let a network specify how fast the state changes. A numerical solver chooses where to evaluate that rule.',
    '残差块接收状态并加上修正。缩小步长，可以想象隐状态沿连续路径移动。神经常微分方程（ODE）让网络规定状态变化多快，数值求解器决定在哪里计算这条规则。',
  ),
  mechanism: t(
    'Write the state as z(t) and the learned velocity as f. The explicit Euler step is one possible discretization. For a terminal loss, the column adjoint a is its gradient with respect to the state. Starting from the final loss gradient, integrate the adjoint dynamics backward to accumulate parameter sensitivities. The solver may take different numbers of evaluations on different problems.',
    '记状态为 z(t)，学习到的速度为 f。显式欧拉步是一种离散化。对终点损失，列形式的伴随量 a 是损失对状态的梯度。从终点损失梯度开始，反向积分伴随动力学以累积参数敏感度。求解器在不同问题上可能使用不同的函数调用次数。',
  ),
  formula: String.raw`\begin{aligned}\dot z&=f_\theta(z,t),\quad z_{k+1}=z_k+h f_\theta(z_k,t_k)\\\dot a&=-(\partial_z f_\theta)^\top a,\quad a(T)=\nabla_{z(T)}L\\\nabla_\theta L&=\int_0^T(\partial_\theta f_\theta)^\top a(t)\,dt\end{aligned}`,
  walk: t(
    'For dz/dt = −z with initial value 1, the exact answer at time 1 is exp(−1), about 0.368. Two Euler steps of size 0.5 give 0.25. Four give about 0.316. More evaluations can buy accuracy without adding any model parameters.',
    '对 dz/dt = −z，初值为 1，时刻 1 的精确答案为 exp(−1)，约 0.368。两个步长 0.5 的欧拉步给出 0.25。四步约为 0.316。多算几次可以提高精度，无须增加任何模型参数。',
  ),
  experiment: t(
    'On MNIST, Table 1 reports 0.42% error with 0.22 million parameters for ODE-Net and 0.41% with 0.60 million for the ResNet. In the separate latent trajectory experiment, the models observe irregular subsets of a synthetic spiral and predict 100 later time points.',
    '在 MNIST 上，表 1 的 ODE-Net 用 22 万参数，错误率 0.42%，ResNet 用 60 万参数，错误率 0.41%。另一个潜轨迹实验让模型观察合成螺旋的不规则采样子集，再预测后续 100 个时刻。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How does observing more of the spiral change prediction?',
      '多看到几个螺旋点，预测会怎样？',
    ),
    metric: t('Predictive root mean squared error', '预测均方根误差'),
    unit: '',
    precision: 4,
    direction: 'lower',
    rows: [
      [t('RNN · 30', 'RNN · 30'), 0.3937],
      [t('ODE · 30', 'ODE · 30'), 0.1642],
      [t('RNN · 50', 'RNN · 50'), 0.3202],
      [t('ODE · 50', 'ODE · 50'), 0.1502],
      [t('RNN · 100', 'RNN · 100'), 0.1813],
      [t('ODE · 100', 'ODE · 100'), 0.1346],
    ],
    pair: [0, 5],
    at: t(
      'Table 2, simulated trajectories. The suffix gives observed points out of 100.',
      '表 2，模拟轨迹。后缀为 100 个点中观测到的数量。',
    ),
  },
  interpretation: t(
    'At 30 observations the gap is 0.2295 in favor of the latent ODE. With all 100 observations it is 0.0467. Compare within one observation budget before attributing changes to the architecture.',
    '观测 30 个点时，潜 ODE 误差低 0.2295。观测全部 100 个点时差 0.0467。应在相同观测预算下比较，再判断架构的作用。',
  ),
  caveat: t(
    'Solving backward with finite precision need not retrace the forward path exactly. Memory savings from the continuous adjoint depend on the solver strategy. Parameter count alone does not measure runtime.',
    '有限精度反向求解未必精确重走前向路径。连续伴随法节省多少内存取决于求解策略。参数量无法单独衡量运行时间。',
  ),
  next: {
    title: 'Deep Residual Learning for Image Recognition',
    url: 'https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/He_Deep_Residual_Learning_CVPR_2016_paper.pdf',
    guide: 'deep-residual-learning-image-recognition',
    where: t(
      'Residual learning, the shortcut formulation in Section 3',
      '残差学习，第 3 节的捷径形式',
    ),
    lesson: t(
      'Compare a residual stack with the displayed Euler step. A conventional stack can have independent parameters at each depth. An ODE defines one time-dependent field that can be evaluated at many points.',
      '把残差堆叠与上式欧拉步对照。普通堆叠可以逐层使用独立参数。ODE 定义的是同一个随时间变化、可在许多位置求值的场。',
    ),
  },
  checks: [
    [
      t(
        'Why is one Euler step so inaccurate for this decay?',
        '为什么此处衰减只走一步欧拉法误差这么大？',
      ),
      t(
        'It uses the initial slope −1 for the entire interval and lands at zero. The true slope magnitude decreases as the state shrinks.',
        '它整段都用初始斜率 −1，最后到零。实际斜率幅度随状态缩小而降低。',
      ),
    ],
    [
      t(
        'Does an adaptive solver always use fewer calls than a fixed solver?',
        '自适应求解器总比固定步长调用少吗？',
      ),
      t(
        'No. Tight tolerance or rapidly changing dynamics can require smaller steps and rejected proposals. Record function evaluations and error together.',
        '不一定。严格容差或快速变化的动力学可能要求更小步长，还会有试探步被拒绝。应同时记录函数调用数和误差。',
      ),
    ],
  ],
  locations: t(
    'Adjoint sensitivity in Section 2, Table 1 on p. 3 and the extrapolation experiment in Table 2 on p. 8.',
    '第 2 节伴随敏感度、第 3 页表 1 和第 8 页表 2 的外推实验。',
  ),
  model: trace(
    'experiment',
    t('How much error is left after N Euler steps?', 'N 个欧拉步后还剩多少误差？'),
    t('Steps N', '步数 N'),
    t(
      'Solve dz/dt = −z from z(0) = 1 up to time 1. Use equal steps and compare with the exact exponential. This is a fixed-step teaching solver.',
      '从 z(0) = 1 解 dz/dt = −z 到时刻 1。用等步长，与精确指数解对照。这是定步长教学求解器。',
    ),
    3,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 16.0, 20.0, 32.0, 64.0, 128.0],
    { label: t('Step size', '步长'), tex: String.raw`1/@x`, compute: (x) => 1 / x },
    {
      label: t('Final state', '终点状态'),
      tex: String.raw`(1-@a)^{@x}`,
      compute: (x, a) => (1 - a) ** x,
    },
    {
      label: t('Absolute error', '绝对误差'),
      tex: String.raw`\lvert @b-e^{-1}\rvert`,
      compute: (_x, _a, b) => Math.abs(b - Math.exp(-1)),
    },
  ),
} satisfies Review;
