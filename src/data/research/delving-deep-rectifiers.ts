import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'delving-deep-rectifiers',
  edition: 'ICCV 2015',
  question: t(
    'What happens to the negative half of a neuron’s input?',
    '神经元输入的负半边去哪了？',
  ),
  baseline: t(
    'A rectified linear unit (ReLU) passes a positive input unchanged and maps a negative one to zero. What if the negative side also carried useful information? A parametric rectifier (PReLU) learns a slope for that side. The slope affects both the output and the scale needed for stable initialization.',
    '整流线性单元（ReLU）让正输入原样通过，负输入变零。若负半边也含有用信息呢？参数化整流单元（PReLU）学习负半边的斜率。这个斜率既影响输出，也影响稳定初始化所需的尺度。',
  ),
  mechanism: t(
    'For symmetric preactivations z, each half contributes half the second moment. A negative-side slope a multiplies its half by a². With n independent input terms and centered independent weights, preserve the next preactivation’s second moment by balancing the factor n times the weight variance against this retained fraction.',
    '若预激活 z 分布对称，正负两边各占二阶矩一半。负侧斜率 a 让那一半乘以 a²。若 n 项输入独立、权重独立且均值为零，就让 n 乘权重方差与保留比例相抵，维持下一层预激活的二阶矩。',
  ),
  formula: String.raw`\begin{aligned}f_a(z)&=\max(0,z)+a\min(0,z)\\\mathbb E[f_a(z)^2]&=\tfrac{1+a^2}{2}\mathbb E[z^2]\\\operatorname{Var}(W)&=\frac{2}{(1+a^2)n}\end{aligned}`,
  walk: t(
    'For z = −4 and a = 0.25 the output is −1 and the local derivative with respect to a is −4. With n = 128 and ordinary ReLU the initial weight standard deviation is √(2/128) = 0.125. At a = 1 the activation is linear and the variance falls to 1/128.',
    '取 z = −4、a = 0.25，输出为 −1，对 a 的局部导数为 −4。n = 128 且使用普通 ReLU 时，初始权重标准差是 √(2/128) = 0.125。a = 1 时激活变成线性，方差降到 1/128。',
  ),
  experiment: t(
    'On ImageNet model A, Table 4 reports multiscale classification errors for a matched activation comparison. Top-five error moves from 6.51% to 6.28%. Separately, the 30-layer ReLU initialization demonstration shows the new initialization converging while the compared Xavier run stalls.',
    '在 ImageNet 模型 A 上，表 4 用相应设置比较不同激活的多尺度分类错误率。前五错误率由 6.51% 降至 6.28%。另一个 30 层 ReLU 初始化演示中，新初始化能收敛，对照的 Xavier 运行停滞。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does learning the slope help the first guess?', '学习负斜率对首选判断有帮助吗？'),
    metric: t('Top-one error', '首选错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('ReLU', 'ReLU'), 24.02],
      [t('PReLU', 'PReLU'), 22.97],
    ],
    pair: [0, 1],
    at: t(
      'Table 4, model A, multiscale top-one error on ImageNet validation',
      '表 4，模型 A，ImageNet 验证集多尺度首选错误率',
    ),
  },
  interpretation: t(
    'The top-one gain is 1.05 percentage points. The top-five gain is 0.23. The 4.94% headline top-five error combines multiple networks. It cannot be credited to the learned negative slope alone.',
    '首选改善 1.05 个百分点，前五改善 0.23 个点。标题结果的前五错误率 4.94% 来自多网络集成，不能全归功于学习负侧斜率。',
  ),
  caveat: t(
    'The symmetry assumption is an initialization model. Learned activations can be asymmetric. Preserving a second moment does not certify that every gradient direction remains well conditioned.',
    '对称假设描述初始化时的模型。学到的激活可以不对称。保持二阶矩并不能保证每个梯度方向的条件都良好。',
  ),
  next: {
    title: 'Understanding the difficulty of training deep feedforward neural networks',
    url: 'https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf',
    guide: 'understanding-difficulty-training-deep-feedforward',
    where: t(
      'Understanding the Difficulty of Training Deep Feedforward Networks, Section 4.2',
      '深层前馈网络训练困难，第 4.2 节',
    ),
    lesson: t(
      'Glorot initialization balances incoming and outgoing fan counts under a near-linear assumption. Identify the additional factor introduced by losing half the second moment with ReLU.',
      'Glorot 初始化在近线性假设下平衡输入和输出连接数。可以找出 ReLU 损失一半二阶矩后多出的因子。',
    ),
  },
  checks: [
    [
      t('Is half the second moment the same as half the variance?', '二阶矩减半就是方差减半吗？'),
      t(
        'A rectifier can introduce a nonzero mean. Variance subtracts the squared mean from the second moment, so they need not agree.',
        '整流会使均值偏离零。方差要从二阶矩减掉均值的平方，因此两者未必相同。',
      ),
    ],
    [
      t('Which samples directly train the negative slope?', '哪些样本直接训练负侧斜率？'),
      t(
        'Negative preactivations contribute their value times the upstream gradient. The positive branch is independent of a.',
        '负预激活贡献自身数值乘上游梯度。正分支与 a 无关。',
      ),
    ],
  ],
  locations: t(
    'Section 2.1 on PReLU, Section 2.2 on initialization, the 30-layer comparison on p. 5 and Table 4.',
    '第 2.1 节的 PReLU、第 2.2 节初始化、第 5 页 30 层对比与表 4。',
  ),
  model: trace(
    'experiment',
    t('How does the slope change the starting scale?', '斜率怎样改变初始尺度？'),
    t('Negative-side slope', '负侧斜率'),
    t(
      'Use 128 incoming terms and symmetric preactivations. Convert the retained second moment to the weight variance and then to a standard deviation.',
      '输入项数为 128，预激活分布对称。从二阶矩保留比例推出权重方差，再换算为标准差。',
    ),
    3,
    [0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Retained fraction', '保留比例'),
      tex: String.raw`(1+@x^2)/2`,
      compute: (x) => (1 + x ** 2) / 2,
    },
    {
      label: t('Weight variance', '权重方差'),
      tex: String.raw`1/(128\cdot @a)`,
      compute: (_x, a) => 1 / (128 * a),
    },
    {
      label: t('Standard deviation', '标准差'),
      tex: String.raw`\sqrt{@b}`,
      compute: (_x, _a, b) => Math.sqrt(b),
    },
  ),
} satisfies Review;
