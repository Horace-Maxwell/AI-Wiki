import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'physics-informed-deep-learning-part',
  edition: 'arXiv 1711.10561v1',
  fullText: 'https://arxiv.org/pdf/1711.10561v1',
  question: t(
    'Can an equation supply a training signal where no labels exist?',
    '没有标签的地方，方程能提供训练信号吗？',
  ),
  baseline: t(
    'Draw a curve through a few measured points. Many curves fit, including ones that change impossibly fast between observations. In a time-dependent field the same ambiguity arises across both space and time. A known evolution law adds another way to reject bad fits.',
    '让曲线穿过几个测量点，有很多画法，有些在观测点之间快得不合常理。随时间变化的场在空间和时间上都有这种歧义。已知演化规律又给了一种淘汰错误拟合的办法。',
  ),
  mechanism: t(
    'For Burgers’ equation, u is a predicted scalar field. Automatic differentiation gives its time derivative, slope and curvature. Combine those terms into a residual f, which vanishes for an exact solution. Add the average squared residual at interior check points to the average squared discrepancy on initial and boundary data. Both terms update the same network.',
    '在伯格斯方程里，u 是预测的标量场。自动微分给出时间导数、空间斜率和曲率。把它们合成残差 f，精确解的残差为零。内部检查点的残差平方均值，加上初始和边界数据的误差平方均值。两项共同更新同一个网络。',
  ),
  formula: String.raw`\begin{aligned}f_\theta&=u_t+uu_x-\frac{0.01}{\pi}u_{xx}\\L_u&=\frac1{N_u}\sum_i(u_\theta(t_i,x_i)-y_i)^2\\L&=L_u+\frac1{N_f}\sum_j f_\theta(\tau_j,\xi_j)^2\end{aligned}`,
  walk: t(
    'Test a deliberately simple field u = x − ct at time 0 and position 0.5. Its derivatives are −c, 1 and 0. With c = 0.2 the residual is 0.3, contributing 0.09 before averaging. Choosing c = 0.5 makes this one check pass. At x = −0.5 it then fails by a full unit.',
    '故意试一个简单的场 u = x − ct，在时刻 0、位置 0.5 处检查。三个导数为 −c、1、0。取 c = 0.2，残差是 0.3，平均前贡献 0.09。选 c = 0.5 能通过这一点，在 x = −0.5 处却整整差 1。',
  ),
  experiment: t(
    'The authors use zero boundary values at x = ±1 and initial field −sin(πx). With 100 initial and boundary samples and 10,000 equation checks, a nine-layer network attained relative L2 error 0.00067 against the reference solution. This test error divides the norm of the field error by the norm of the reference.',
    '作者在 x = ±1 取零边界，初值为 −sin(πx)。用 100 个初始和边界样本、10,000 个方程检查点，九层网络相对参考解的 L2 误差为 0.00067。该测试量用场误差的范数除以参考解的范数。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does adding more equation checks always help?', '方程检查点越多效果就越好吗？'),
    metric: t('Relative L2 error', '相对 L2 误差'),
    unit: '',
    precision: 5,
    direction: 'lower',
    rows: [
      [t('2,000', '2,000'), 0.066],
      [t('4,000', '4,000'), 0.27],
      [t('6,000', '6,000'), 0.0072],
      [t('7,000', '7,000'), 0.00068],
      [t('8,000', '8,000'), 0.0022],
      [t('10,000', '10,000'), 0.00067],
    ],
    pair: [0, 5],
    at: t(
      'Table 1, row with 100 observations, columns give collocation counts',
      '表 1，固定 100 个观测，列为配置点数',
    ),
  },
  interpretation: t(
    'At 4,000 points the error is higher than at 2,000. The fine distinction between 7,000 and 10,000 is only 0.00001 in this table. A single row cannot tell us how much the training runs fluctuate.',
    '4,000 点的误差比 2,000 点还大。表中 7,000 与 10,000 点仅差 0.00001。单行结果无法说明重复训练会波动多少。',
  ),
  caveat: t(
    'A zero field satisfies the differential equation and both side boundaries yet violates most initial values. Even a small sampled residual leaves room for a sharp feature between samples. Check the field against an independent reference or a refined numerical solution.',
    '全零场满足微分方程和两侧边界，却违背大多数初值。即使抽样残差很小，点间也可能藏着尖锐变化。还应对照独立参考解或加密网格后的数值解。',
  ),
  next: {
    title: 'GraphCast: Learning skillful medium-range global weather forecasting',
    url: 'https://arxiv.org/pdf/2212.12794v2',
    guide: 'graphcast',
    where: t(
      'GraphCast, Figure 1 and the training objective on p. 4',
      'GraphCast 图 1 和第 4 页训练目标',
    ),
    lesson: t(
      'GraphCast learns a six-hour transition by comparing predictions to later weather states. Here the model can receive an error signal from a derivative relation at an unlabeled location.',
      'GraphCast 通过和之后的天气状态比较来学习六小时转移。这里的模型在无标注位置也能从导数关系得到误差信号。',
    ),
  },
  checks: [
    [
      t(
        'If we double the number of identical residuals, does their loss double?',
        '把完全相同的残差复制一遍，损失会翻倍吗？',
      ),
      t(
        'Replicating the whole set doubles its sum and its count. The mean stays fixed. Adding new locations can change that mean.',
        '复制整组会让总和和计数一起翻倍，均值不变。加入新位置则可能改变均值。',
      ),
    ],
    [
      t(
        'Why keep the curvature term if it vanished in the example?',
        '例子里的曲率项为零，为什么还要保留它？',
      ),
      t(
        'The test field is linear in space. A curved field generally has nonzero second derivative, so removing that term changes the governing equation.',
        '示例场在空间上是线性的。弯曲的场通常有非零二阶导数，去掉这项会改变控制方程。',
      ),
    ],
  ],
  locations: t(
    'Continuous-time model, Equation 3 and loss on pp. 5–6, Figure 1 and Table 1 on pp. 8–9.',
    '连续时间模型、第 5–6 页式 3 及损失、第 8–9 页图 1 与表 1。',
  ),
  model: trace(
    'experiment',
    t('When can a wrong field pass one check?', '错误的场何时也能通过单点检查？'),
    t('Speed c', '速度 c'),
    t(
      'Use u = x − ct at t = 0 and x = 0.5. Change the speed c. Curvature is zero, so the last step squares the sum of the time and transport terms.',
      '在 t = 0、x = 0.5 处使用 u = x − ct。改变速度 c。曲率为零，最后一步取时间项与输运项之和的平方。',
    ),
    4,
    [-0.5, -0.25, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.75, 1.0],
    { label: t('Time derivative', '时间导数'), tex: String.raw`-@x`, compute: (x) => -x },
    {
      label: t('Equation residual', '方程残差'),
      tex: String.raw`@a+0.5`,
      compute: (_x, a) => a + 0.5,
    },
    {
      label: t('Squared residual', '残差平方'),
      tex: String.raw`@b^2`,
      compute: (_x, _a, b) => b * b,
    },
  ),
} satisfies Review;
