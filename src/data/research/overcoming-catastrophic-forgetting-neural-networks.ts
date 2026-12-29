import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'overcoming-catastrophic-forgetting-neural-networks',
  edition: 'PNAS 2017 · arXiv 1612.00796v2',
  fullText: 'https://arxiv.org/pdf/1612.00796v2',
  question: t('Which weights should a network hesitate to change?', '网络应该慎重修改哪些权重？'),
  baseline: t(
    'Learn one task and train the same network on a second. Some changes leave the first task nearly untouched. Others erase a crucial distinction. Elastic weight consolidation (EWC) makes changing a sensitive parameter more expensive than changing a flexible one.',
    '学会一个任务，再用同一网络学第二个。有些改动几乎不影响旧任务，有些却会抹去关键区别。弹性权重巩固（EWC）让改变敏感参数的代价高于改变灵活参数。',
  ),
  mechanism: t(
    'After task A store its solution θ* and estimate diagonal Fisher information F. In the model-based definition, average the squared derivative of log probability over inputs and model outputs. A local Gaussian approximation to the old parameter posterior gives a weighted quadratic penalty. Add it to the new task loss with strength λ.',
    '任务 A 结束后保存解 θ*，估计费舍尔信息的对角项 F。按模型分布定义，对输入和模型输出求对数概率导数平方的期望。对旧参数后验作局部高斯近似，得到带权二次惩罚。用强度 λ 将它加到新任务损失上。',
  ),
  formula: String.raw`\begin{aligned}F_i&=\mathbb E[(\partial_{\theta_i}\log p_{\theta^*}(y\mid x))^2]\\L&=L_B(\theta)+\frac{\lambda}{2}\sum_i F_i(\theta_i-\theta_i^*)^2\\\theta_{\rm toy}&=\frac{b+\lambda F a}{1+\lambda F}\end{aligned}`,
  walk: t(
    'Take one old optimum a = 2 and new loss (θ − 8)²/2 with optimum b = 8. Set λ = 1 and F = 3. The new optimum solves θ − 8 + 3(θ − 2) = 0, giving 3.5. The same change in a coordinate with F = 0 would incur no penalty.',
    '取旧最优点 a = 2，新损失为 (θ − 8)²/2，最优点 b = 8。设 λ = 1、F = 3。新的最优点满足 θ − 8 + 3(θ − 2) = 0，得到 3.5。若另一坐标 F = 0，同样的改动不会受罚。',
  ),
  experiment: t(
    'The experiments use permuted MNIST and sequential experience across ten Atari games. On the games, the plain sequential agent struggles to retain more than one game. The EWC system retains useful behavior across several, with a task-recognition mechanism, game-specific gains and biases and separate replay memories. Compare it with the individual agents as well as the sequential baseline.',
    '实验使用像素置换的 MNIST 和依次体验的十个 Atari 游戏。普通顺序智能体很难保留一个以上的游戏。EWC 系统在多个游戏中保留有用行为，也配有任务识别机制、游戏专用增益和偏置以及独立回放记忆。既要对照顺序基线，也要对照独立智能体。',
  ),
  comparison: {
    kind: 'example',
    title: t('Where does a protected parameter settle?', '受保护的参数会停在哪里？'),
    metric: t('Minimizer of the combined loss', '联合损失最小点'),
    unit: '',
    precision: 1,
    direction: 'neutral',
    rows: [
      [t('F = 0', 'F = 0'), 8.0],
      [t('F = 1', 'F = 1'), 5.0],
      [t('F = 3', 'F = 3'), 3.5],
      [t('F = 9', 'F = 9'), 2.6],
    ],
    pair: [0, 3],
    at: t(
      'Scalar illustration, a = 2, b = 8, λ = 1 and unit new-task curvature',
      '标量示例，a = 2、b = 8、λ = 1，新任务曲率为一',
    ),
  },
  interpretation: t(
    'Increasing importance moves the solution toward the old optimum. That also leaves a larger error on the new task. The chart illustrates the compromise without turning a game score into an importance estimate.',
    '重要性增加，解更靠近旧最优点。代价是新任务误差更大。图展示这种取舍，没有将游戏分数当成重要性估计。',
  ),
  caveat: t(
    'A diagonal matrix ignores combinations of parameters that can move together. The paper finds the approximation underestimates parameter uncertainty. A local penalty may be inaccurate after large moves or many tasks.',
    '对角矩阵忽略了能协同移动的参数组合。论文发现这种近似低估参数不确定性。大幅移动或积累许多任务后，局部惩罚可能失准。',
  ),
  next: {
    title: 'The Lottery Ticket Hypothesis: Finding Sparse, Trainable Neural Networks',
    url: 'https://arxiv.org/pdf/1803.03635v5',
    guide: 'lottery-ticket-hypothesis',
    where: t(
      'Lottery Ticket Hypothesis, mask and reinitialization controls in Section 2',
      '彩票假说，第 2 节的掩码与重新初始化对照',
    ),
    lesson: t(
      'A magnitude rule can prune a small weight. A Fisher rule can protect that same weight if changing it strongly affects predictions. Compare the quantities each rule measures.',
      '按绝对值可能剪掉一个小权重。若改动它会强烈影响预测，费舍尔规则却可能保护它。可以比较两种规则各自测量的量。',
    ),
  },
  checks: [
    [
      t('What happens when λ is zero?', 'λ 为零时怎样？'),
      t(
        'The old-task penalty disappears. The example moves to the new optimum 8, regardless of F.',
        '旧任务惩罚消失。例子会走到新最优点 8，与 F 无关。',
      ),
    ],
    [
      t(
        'Why can an apparently unimportant weight still matter?',
        '看似不重要的权重为什么仍可能有用？',
      ),
      t(
        'F is a local estimate on a chosen distribution. Other parameters or inputs may change, and a diagonal estimate cannot capture every joint effect.',
        'F 是特定分布上的局部估计。其他参数或输入可能变化，对角估计也无法捕捉所有联合作用。',
      ),
    ],
  ],
  locations: t(
    'Penalty derivation on p. 3, Figure 2 on permuted MNIST and Figure 3 with the Atari controls on pp. 5–6.',
    '第 3 页惩罚推导、图 2 的置换 MNIST 与第 5–6 页图 3 的 Atari 对照。',
  ),
  model: trace(
    'experiment',
    t('How far will the new task move the old solution?', '新任务能把旧解推多远？'),
    t('Importance F', '重要性 F'),
    t(
      'Fix the old optimum at 2 and the new one at 8, with λ = 1. Move the estimated importance F and solve the quadratic exactly.',
      '固定旧最优点 2、新最优点 8，λ = 1。改变估计重要性 F，精确求解二次目标。',
    ),
    6,
    [0.0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 7.0, 9.0],
    {
      label: t('Weighted target', '加权目标'),
      tex: String.raw`8+2\cdot @x`,
      compute: (x) => 8 + 2 * x,
    },
    { label: t('Total curvature', '总曲率'), tex: String.raw`1+@x`, compute: (x, _a) => 1 + x },
    {
      label: t('New solution', '新解'),
      tex: String.raw`\frac{@a}{@b}`,
      compute: (_x, a, b) => a / b,
    },
  ),
} satisfies Review;
