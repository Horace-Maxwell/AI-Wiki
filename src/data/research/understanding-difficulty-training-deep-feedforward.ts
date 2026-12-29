import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'understanding-difficulty-training-deep-feedforward',
  edition: 'AISTATS 2010',
  question: t(
    'How large should a weight be before the first update?',
    '第一次更新前，权重该设多大？',
  ),
  baseline: t(
    'Add a hundred independent signals of similar size and their sum can dwarf any one of them. Make the weights tiny and the signal dies layer by layer. Initialization must also consider what happens when gradients travel back through the same weights in the opposite direction.',
    '把一百个尺度相近的独立信号相加，总和的波动可能远大于单项。权重太小，信号又逐层消失。初始化还得考虑梯度反向穿过同一批权重时的情形。',
  ),
  mechanism: t(
    'Near the linear region of tanh, suppose inputs and weights are independent, centered and have comparable variances within each group. With n inputs and m outputs, forward variance scales by n times the weight variance v. The analogous backward estimate uses m. The normalized initialization balances both by averaging the two fan counts before taking the reciprocal.',
    '在 tanh 近似线性的区域，假设输入与权重独立、均值为零，各组内部方差相近。输入数 n、输出数 m 时，前向方差约乘以权重方差 v 的 n 倍。反向估算改用 m。归一化初始化将两个连接数先取平均再求倒数，兼顾两个方向。',
  ),
  formula: String.raw`\begin{aligned}\operatorname{Var}(Wx)&\approx nv\operatorname{Var}(x)\\\operatorname{Var}(W^\top g)&\approx mv\operatorname{Var}(g)\\v&=\frac{2}{n+m},\quad W_{ij}\sim U[-a,a],\quad a=\sqrt{\frac6{n+m}}\end{aligned}`,
  walk: t(
    'At n = 100 and m = 300 the target variance is 0.005. A uniform draw needs half-width √0.015, about 0.1225, since a symmetric uniform variable has variance a²/3. The estimated multipliers are 0.5 forward and 1.5 backward. Neither equals 1.',
    'n = 100、m = 300 时，目标方差为 0.005。对称均匀变量方差为 a²/3，因此需要半宽 √0.015，约 0.1225。估计的前向倍数为 0.5，反向为 1.5。两者都不等于 1。',
  ),
  experiment: t(
    'Table 1 compares activations and initialization on several image tasks. In the Shapeset column the change is large for tanh. For CIFAR-10 the tanh test error moves from 55.9% to 52.92%. The softsign baseline starts at a different point.',
    '表 1 在多项图像任务比较激活与初始化。Shapeset 列里 tanh 的变化很大。CIFAR-10 上 tanh 测试错误率从 55.9% 降至 52.92%。softsign 基线的起点不同。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which activation benefits most on Shapeset?', 'Shapeset 上哪种激活获益更大？'),
    metric: t('Shapeset error', 'Shapeset 错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Tanh', 'Tanh'), 27.15],
      [t('Softsign', 'Softsign'), 16.27],
      [t('Softsign N', 'Softsign N'), 16.06],
      [t('Tanh N', 'Tanh N'), 15.6],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, Shapeset column. N denotes normalized initialization.',
      '表 1，Shapeset 列。N 表示归一化初始化。',
    ),
  },
  interpretation: t(
    'Normalized initialization reduces tanh error by 11.55 percentage points. Softsign improves by 0.21. Comparing across activations alone would miss that interaction.',
    '归一化初始化让 tanh 错误率下降 11.55 个百分点，softsign 改善 0.21 个点。只比较不同激活会错过这种交互。',
  ),
  caveat: t(
    'Training can correlate weights and activations. Saturation changes the local derivative. Keeping variance in range is also weaker than preserving lengths in every direction of a layer’s Jacobian.',
    '训练可能让权重与激活相关。饱和会改变局部导数。将方差维持在合适范围，也弱于让层的雅可比矩阵沿所有方向保持长度。',
  ),
  next: {
    title:
      'Delving Deep into Rectifiers: Surpassing Human-Level Performance on ImageNet Classification',
    url: 'https://www.cv-foundation.org/openaccess/content_iccv_2015/papers/He_Delving_Deep_into_ICCV_2015_paper.pdf',
    guide: 'delving-deep-rectifiers',
    where: t(
      'Delving Deep into Rectifiers, Section 2.2 on initialization',
      '深入整流器，第 2.2 节的初始化',
    ),
    lesson: t(
      'A rectifier discards a portion of the input energy. Revisit which second moment survives before applying a variance rule derived for a nearly linear activation.',
      '整流器会舍掉部分输入能量。套用近线性激活的方差规则前，重新算一遍保留下来的二阶矩。',
    ),
  },
  checks: [
    [
      t('When are both multipliers one?', '两个倍数什么时候都为一？'),
      t(
        'When n and m are equal, v is the reciprocal of either width under these assumptions.',
        'n 和 m 相等时，在上述假设下 v 就是任一宽度的倒数。',
      ),
    ],
    [
      t(
        'Can 0.005 be used as the standard deviation in the example?',
        '例子中的 0.005 可以当标准差吗？',
      ),
      t(
        'It is the variance. The standard deviation is its square root, about 0.0707. A uniform half-width is larger still.',
        '它是方差。标准差为其平方根，约 0.0707。均匀分布半宽还要更大。',
      ),
    ],
  ],
  locations: t(
    'Section 4.2 and normalized initialization on pp. 5–6, Table 1 on p. 7.',
    '第 4.2 节与第 5–6 页的归一化初始化，第 7 页表 1。',
  ),
  model: trace(
    'experiment',
    t('What does widening the output do to the input signal?', '输出变宽会怎样影响输入信号？'),
    t('Output width m', '输出宽度 m'),
    t(
      'Fix 100 inputs and the nearly linear approximation. Observe the forward variance multiplier as the output width changes.',
      '固定 100 个输入，采用近线性近似。观察输出宽度变化时前向方差的倍数。',
    ),
    8,
    [25.0, 50.0, 75.0, 100.0, 125.0, 150.0, 200.0, 250.0, 300.0, 400.0, 500.0],
    { label: t('Fan sum', '连接数之和'), tex: String.raw`100+@x`, compute: (x) => 100 + x },
    { label: t('Weight variance', '权重方差'), tex: String.raw`2/@a`, compute: (_x, a) => 2 / a },
    {
      label: t('Forward factor', '前向倍数'),
      tex: String.raw`100\cdot @b`,
      compute: (_x, _a, b) => 100 * b,
    },
  ),
} satisfies Review;
