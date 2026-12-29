import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'flow-matching-generative-modeling',
  edition: 'arXiv 2210.02747v2',
  fullText: 'https://arxiv.org/pdf/2210.02747v2',
  question: t(
    'Can we teach a model the speed of a journey without simulating it?',
    '不模拟整趟旅程，能教会模型沿途的速度吗？',
  ),
  baseline: t(
    'Training a continuous normalizing flow through an ordinary differential equation solver can be expensive. Flow matching hands the network a point at a random time and asks which way it should move. The training example comes from a path with a known derivative.',
    '通过常微分方程求解器训练连续归一化流，开销可能很大。流匹配把随机时刻的一个点交给网络，问它该往哪儿走。训练样本来自一条导数已知的路径。',
  ),
  mechanism: t(
    'Draw Gaussian noise x₀ and an independent data example x₁. Choose a small positive final noise scale σ. On this conditional optimal transport path, shrink the noise coefficient linearly while adding the data term. Fit a velocity v by squared error. At a fixed place and time its optimal prediction averages the velocities of the possible pairs passing through there.',
    '抽取高斯噪声 x₀ 和独立的数据样本 x₁。选较小的正数 σ 作为终点噪声尺度。在这条条件最优传输路径上，线性缩小噪声系数并加入数据项。用平方误差拟合速度 v。在给定时空位置，最优预测是对可能经过此处的样本对的速度取条件平均。',
  ),
  formula: String.raw`\begin{aligned}x_t&=[1-(1-\sigma)t]x_0+tx_1\\u&=\frac{dx_t}{dt}=x_1-(1-\sigma)x_0\\L&=\mathbb E_{t,x_0,x_1}\|v_\theta(t,x_t)-u\|^2\end{aligned}`,
  walk: t(
    'Use x₀ = −2, x₁ = 3 and σ = 0.1. The target velocity is 4.8. Halfway along the path the point is at 0.4. At t = 1 it reaches 2.8, since a tenth of the initial noise remains.',
    '取 x₀ = −2、x₁ = 3、σ = 0.1。目标速度为 4.8。走到一半时位置是 0.4，t = 1 到达 2.8，因为还留有十分之一的初始噪声。',
  ),
  experiment: t(
    'Table 1 compares methods on matched architectures. In the 64 × 64 ImageNet columns, DDPM, flow matching with a diffusion path and flow matching with the conditional transport path use 264, 187 and 138 function evaluations respectively. Generation still integrates a learned field.',
    '表 1 在对应架构下比较方法。看 64 × 64 的 ImageNet 栏，DDPM、采用扩散路径的流匹配、采用条件传输路径的流匹配分别调用函数 264、187、138 次。生成时仍要对学得的场积分。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does the choice of path matter within flow matching?', '流匹配内部换路径有影响吗？'),
    metric: t('ImageNet 64 FID', 'ImageNet 64 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('DDPM', 'DDPM'), 17.36],
      [t('FM · diffusion', '流匹配 · 扩散'), 16.88],
      [t('FM · OT', '流匹配 · 最优传输'), 14.45],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, ImageNet 64 × 64, FID columns at the reported solver settings',
      '表 1，ImageNet 64 × 64，论文求解设置下的 FID 列',
    ),
  },
  interpretation: t(
    'The two flow matching rows differ by 2.43 FID points and 49 evaluations. This is a useful operating point comparison. An equal-evaluation curve would answer how much quality one gets for a fixed number of calls.',
    '两行流匹配相差 2.43 个 FID 点和 49 次函数调用。这里比较的是两个实用运行设置。要看固定调用数下的质量，还得画等预算曲线。',
  ),
  caveat: t(
    'Straight lines for individual training pairs can yield curved trajectories in the averaged field. Conditional optimality does not prove globally optimal transport between the full distributions.',
    '每对训练样本走直线，平均后的场却可能产生曲线。条件最优无法证明两个完整分布之间的传输全局最优。',
  ),
  next: {
    title: 'Score-Based Generative Modeling through Stochastic Differential Equations',
    url: 'https://arxiv.org/pdf/2011.13456v2',
    guide: 'score-based-generative-modeling-through',
    where: t(
      'Score-based SDEs, Section 4.3 and Equation 13',
      '分数随机微分方程，第 4.3 节与公式 13',
    ),
    lesson: t(
      'The probability flow also supplies a deterministic ODE. There the drift is assembled from a forward process and a score. Here the velocity is the supervised target.',
      '概率流同样给出确定性的常微分方程。前者从正向过程和分数构造漂移，这里直接以速度为监督目标。',
    ),
  },
  checks: [
    [
      t('What does the input look like at t = 0?', 't = 0 时输入是什么？'),
      t(
        'Only the sampled noise remains. The target still depends on the hidden example, so a predictor must average over possibilities.',
        '只剩抽取的噪声。目标仍依赖看不到的数据样本，预测器需要对多种可能取平均。',
      ),
    ],
    [
      t('Could a sampler use the pair velocity directly?', '采样器能直接使用样本对的速度吗？'),
      t(
        'That expression needs the unknown destination x₁. At generation time the model receives the current state and time to estimate the marginal velocity.',
        '那个表达式需要未知的目的地 x₁。生成时模型根据当前状态和时间估计边缘速度。',
      ),
    ],
  ],
  locations: t(
    'Section 4.1, Equations 20, 22 and 23 on pp. 5–6, Table 1 on p. 8.',
    '第 4.1 节，第 5–6 页公式 20、22、23，第 8 页表 1。',
  ),
  model: trace(
    'experiment',
    t('Where is the training point at time t?', '训练点在时刻 t 位于哪里？'),
    t('Time t', '时间 t'),
    t(
      'Keep x₀ = −2, x₁ = 3 and σ = 0.1. Follow one known training pair. Notice that the derivative stays constant.',
      '固定 x₀ = −2、x₁ = 3、σ = 0.1，沿一对已知训练样本走。注意导数始终不变。',
    ),
    5,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Noise scale', '噪声尺度'),
      tex: String.raw`1-0.9\cdot @x`,
      compute: (x) => 1 - 0.9 * x,
    },
    { label: t('Noise term', '噪声项'), tex: String.raw`-2\cdot @a`, compute: (_x, a) => -2 * a },
    {
      label: t('Position', '位置'),
      tex: String.raw`@b+3\cdot @x`,
      compute: (x, _a, b) => b + 3 * x,
    },
  ),
} satisfies Review;
