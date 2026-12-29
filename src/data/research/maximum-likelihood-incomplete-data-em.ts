import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'maximum-likelihood-incomplete-data-em',
  edition: 'Journal of the Royal Statistical Society: Series B 1977',
  fullText: 'https://web.mit.edu/6.435/www/Dempster77.pdf',
  question: t(
    'How can you fit a model when the most useful count is hidden?',
    '最有用的计数看不到，还能怎么拟合？',
  ),
  baseline: t(
    'Imagine two ticket types sharing a single scanner total. If their relative frequencies were known we could split the total. If the split were known we could estimate the frequencies. Expectation–maximization (EM) alternates between these two easier calculations.',
    '想象两种票共用一个检票总数。知道相对频率就能拆总数，知道拆分又能估计频率。期望最大化（EM）在两个较容易的计算之间交替。',
  ),
  mechanism: t(
    'Let y denote observed data, z the hidden allocation and θₜ the current parameter. The E step averages the complete-data log likelihood over the current conditional distribution of z. The M step increases that average Q with its distribution held fixed. The improvement in observed log likelihood equals the Q improvement plus a nonnegative posterior divergence under the usual support conditions.',
    '设 y 为观测数据，z 为隐藏分配，θₜ 是当前参数。E 步按现有的 z 条件分布对完整数据对数似然取平均。M 步固定这个分布，提高平均值 Q。在通常的支持集条件下，观测对数似然的增量等于 Q 的增量再加一个非负的后验散度。',
  ),
  formula: String.raw`\begin{aligned}q_t(z)&=p_{\theta_t}(z\mid y),\quad Q(\theta)=\mathbb E_{q_t}\log p_\theta(y,z)\\\ell(\theta)-\ell(\theta_t)&=Q(\theta)-Q(\theta_t)+D_{\rm KL}(q_t\|p_\theta(z\mid y))\\s_t&=\frac{125\theta_t}{2+\theta_t},\qquad\theta_{t+1}=\frac{s_t+34}{s_t+72}\end{aligned}`,
  walk: t(
    'In the paper’s counts (125,18,20,34), split the first group into masses proportional to 2 and θ. The expected count for the θ part is s. With θ = 0.5 it is 25. The update then gives 59/97, about 0.60825. The constant 72 sums the other three counts.',
    '论文的计数是 (125,18,20,34)。第一组按 2 与 θ 的比例拆分，归于 θ 的期望计数为 s。取 θ = 0.5，得到 25。更新给出 59/97，约 0.60825。常数 72 为其余三项计数的和。',
  ),
  experiment: t(
    'Section 1 works through this 197-observation example for eight steps and compares with the directly solved maximum. Section 3’s Theorem 1 covers generalized EM, where raising the expected log likelihood suffices. The paper gives a local contraction factor about 0.132778 for this example.',
    '第 1 节将这 197 个观测算了八步，与直接求出的极大值比较。第 3 节定理 1 覆盖广义 EM，只需提高期望对数似然。论文给出这个例子的局部收缩因子约为 0.132778。',
  ),
  comparison: {
    kind: 'example',
    title: t('How quickly does the hidden split settle?', '隐藏拆分收敛得多快？'),
    metric: t('Parameter estimate', '参数估计'),
    unit: '',
    precision: 6,
    direction: 'neutral',
    rows: [
      [t('Start', '起点'), 0.5],
      [t('Step 1', '第 1 步'), 0.608247],
      [t('Step 2', '第 2 步'), 0.624321],
      [t('Step 3', '第 3 步'), 0.626489],
      [t('Step 8', '第 8 步'), 0.626821],
    ],
    pair: [0, 4],
    at: t(
      'Recalculation of Section 1 from θ₀ = 0.5, using unrounded intermediate values',
      '从 θ₀ = 0.5 复算第 1 节，中间值不取整',
    ),
  },
  interpretation: t(
    'The estimates approach about 0.62682. Their direction is particular to this start. EM’s general promise concerns the likelihood, which can rise even while individual parameters decrease.',
    '估计趋近约 0.62682。上升方向与此次起点有关。EM 的一般保证针对似然，即使某些参数下降，似然也能上升。',
  ),
  caveat: t(
    'A nondecreasing likelihood can approach a local optimum or a stationary point that is not a maximum. If hidden assignments are highly uncertain, each step may reveal little. Check several starts and monitor the likelihood.',
    '非递减的似然可能趋于局部最优点，或趋于并非极大值的驻点。隐藏分配若很不确定，每步进展可能很小。应比较多个起点并跟踪似然。',
  ),
  next: {
    title: 'Latent Dirichlet Allocation',
    url: 'https://www.jmlr.org/papers/volume3/blei03a/blei03a.pdf',
    guide: 'latent-dirichlet-allocation',
    where: t(
      'Latent Dirichlet Allocation, variational inference and parameter estimation',
      '潜在狄利克雷分配，变分推断与参数估计',
    ),
    lesson: t(
      'When an exact conditional distribution is expensive, a simpler family can approximate it. Track whether an algorithm is improving observed likelihood or only a lower bound.',
      '精确条件分布代价高时，可以用较简单的分布族近似。应追踪算法提高的是观测似然还是一个下界。',
    ),
  },
  checks: [
    [
      t('Must the expected count be a whole number?', '期望计数必须是整数吗？'),
      t(
        'No. It averages many possible integer allocations with their posterior weights. Rounding changes the update.',
        '不必。它用后验权重平均许多可能的整数分配。取整会改变更新。',
      ),
    ],
    [
      t('What does a generalized M step give up?', '广义 M 步放宽了哪项要求？'),
      t(
        'It may stop after increasing Q instead of finding its exact maximum. With an exact E step the monotonicity argument still applies.',
        '它在提高 Q 后就可以停下，无须求到精确最大值。若 E 步精确，单调性论证仍适用。',
      ),
    ],
  ],
  locations: t(
    'Section 1, Equations 1.4–1.5, Section 3 Theorem 1 and the example after Equation 3.19.',
    '第 1 节公式 1.4–1.5、第 3 节定理 1 与公式 3.19 后的实例。',
  ),
  model: trace(
    'proof',
    t('Where does one EM step send your guess?', '一次 EM 会把猜测移到哪里？'),
    t('Current estimate', '当前估计'),
    t(
      'Keep all four observed counts fixed. Change only the initial parameter inside (0,1). Look for a value that barely moves.',
      '固定四个观测计数。只在 (0,1) 内改变初始参数，寻找几乎不动的取值。',
    ),
    5,
    [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.62682, 0.7, 0.8, 0.9, 0.95],
    {
      label: t('Hidden share', '隐藏份额'),
      tex: String.raw`\frac{@x}{2+@x}`,
      compute: (x) => x / (2 + x),
    },
    {
      label: t('Expected count', '期望计数'),
      tex: String.raw`125\cdot @a`,
      compute: (_x, a) => 125 * a,
    },
    {
      label: t('New estimate', '新估计'),
      tex: String.raw`\frac{@b+34}{@b+72}`,
      compute: (_x, _a, b) => (b + 34) / (b + 72),
    },
  ),
} satisfies Review;
