import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'new-approach-linear-filtering-prediction',
  edition: 'Transactions of the ASME, 1960',
  question: t(
    'A sensor says 14 and your prediction says 10. Why not split the difference?',
    '传感器读出 14，预测值是 10，为什么不直接取中点？',
  ),
  baseline: t(
    'A position prediction accumulates uncertainty as an object moves. A fresh reading has measurement error of its own. Kalman’s key move is to propagate an estimate of the state together with the covariance of its error. Their relative uncertainties determine how far the next reading should pull the prediction.',
    '物体移动时，位置预测会积累不确定性。新读数也有自己的测量误差。卡尔曼的关键做法是同时递推状态估计和估计误差的协方差。两边的相对不确定性决定新读数要把预测拉动多少。',
  ),
  mechanism: t(
    'For one directly observed coordinate, combine a prior estimate with variance P and a measurement z with error variance R. Assume unbiased, uncorrelated errors and P + R positive. A linear correction adds gain K times the innovation z minus the prediction. Differentiate the new error variance with respect to K and set it to zero. In modern notation a motion matrix F and process covariance Q then propagate uncertainty.',
    '对一个直接观测的坐标，把先验误差方差 P 的估计与测量误差方差 R 的读数 z 合起来。假设两种误差无偏、不相关，且 P + R 为正。线性修正将新息，即读数与预测之差，乘增益 K 再加回。对更新后误差方差关于 K 求导并令其为零。用现代记号，随后由运动矩阵 F 和过程协方差 Q 传播不确定性。',
  ),
  formula: String.raw`\begin{aligned}P^+(K)&=(1-K)^2P+K^2R\\K^\star&=\frac P{P+R},\qquad\hat x^+=\hat x^-+K^\star(z-\hat x^-)\\P^-_{\rm next}&=FP^+F^\top+Q\end{aligned}`,
  walk: t(
    'Take P = 4 and R = 1. The gain is 4/5. The innovation is 14 − 10 = 4, so the estimate moves by 3.2 to 13.2. Its new variance is 0.8. An equal split would give 12 and variance 1.25 under these assumptions.',
    '取 P = 4 和 R = 1。增益为 4/5，新息为 14 − 10 = 4，估计移动 3.2，变成 13.2。新方差为 0.8。若平分权重，估计为 12，在这些假设下方差为 1.25。',
  ),
  experiment: t(
    'Theorem 3 gives recursive equations for optimal linear filtering and prediction. Theorem 4 relates the filtering problem to a noise-free regulator by duality. Example 2 estimates both position and velocity from noisy position readings of a particle with constant unknown velocity. Its noise is correlated, so applying the simple independent-error update unchanged would skip part of the problem.',
    '定理 3 给出最优线性滤波和预测的递推方程。定理 4 通过对偶性把滤波问题与无噪声调节问题联系起来。例 2 用含噪位置读数估计匀速粒子的位置和未知速度。该例的噪声相关，直接照搬简单的不相关误差更新会漏掉部分问题。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'Which gain gives the smallest remaining error variance?',
      '哪个增益让剩余误差方差最小？',
    ),
    metric: t('Updated error variance', '更新后的误差方差'),
    unit: '',
    precision: 4,
    direction: 'lower',
    rows: [
      [t('K = 0', 'K = 0'), 4.0],
      [t('K = 0.25', 'K = 0.25'), 2.3125],
      [t('K = 0.5', 'K = 0.5'), 1.25],
      [t('K = 0.8', 'K = 0.8'), 0.8],
      [t('K = 1', 'K = 1'), 1.0],
    ],
    pair: [0, 4],
    at: t(
      'Scalar calculation with P = 4, R = 1 and uncorrelated errors',
      '标量计算，P = 4、R = 1，误差不相关',
    ),
  },
  interpretation: t(
    'At gain 1 the prediction is discarded and the variance equals the measurement variance. Keeping a 20% share of the old estimate lowers it further. In this example the minimum lies inside the interval because both inputs carry information.',
    '增益为 1 时舍弃预测，方差等于测量方差。保留旧估计 20% 的权重反而能把方差降得更低。本例最小值在区间内部，因为两个输入都带有信息。',
  ),
  caveat: t(
    'The linear minimum-variance argument uses second moments and a specified model. Correlated errors introduce a cross term. A biased sensor can move the estimate systematically in the wrong direction. Optimality within linear rules alone does not establish optimality among every nonlinear estimator.',
    '线性最小方差论证依赖二阶矩和指定模型。误差相关会引入交叉项。有偏传感器可能系统性地把估计拉错方向。在线性规则中最优，尚不足以推出在所有非线性估计器中最优。',
  ),
  next: {
    title: 'On Lines and Planes of Closest Fit to Systems of Points in Space',
    url: 'https://pca.narod.ru/pearson1901.pdf',
    guide: 'lines-planes-closest-fit-systems',
    where: t(
      'On Lines and Planes of Closest Fit, the perpendicular-distance criterion',
      '《最佳拟合直线与平面》中的垂距准则',
    ),
    lesson: t(
      'Pearson minimizes squared distances to a geometric subspace. Kalman minimizes an estimation error using a stochastic model across time. Identify what the residual measures and how uncertainty enters each problem.',
      '皮尔逊最小化到几何子空间的距离平方和，卡尔曼用跨时间的随机模型最小化估计误差。可以辨认两题的残差各量什么，不确定性又在哪里出现。',
    ),
  },
  checks: [
    [
      t(
        'If the sensor agrees exactly, is the measurement useless?',
        '读数与预测恰好一致，测量就没用吗？',
      ),
      t(
        'The correction to the mean is zero, but an informative independent reading still reduces the modeled uncertainty. With the example variances it still falls from 4 to 0.8.',
        '均值修正为零，有信息的独立读数仍能降低模型中的不确定性。沿用示例方差，依然从 4 降至 0.8。',
      ),
    ],
    [
      t('When does splitting the difference become optimal?', '什么时候取中点才最优？'),
      t(
        'Equal positive error variances with zero cross-covariance give K = 1/2. Equal units of measurement alone are insufficient.',
        '正误差方差相等且交叉协方差为零时，K = 1/2。仅仅测量单位相同还不够。',
      ),
    ],
  ],
  locations: t(
    'Introduction footnote 4, Theorems 3–4 on pp. 7–8 and Example 2 on p. 9.',
    '引言脚注 4、第 7–8 页定理 3–4 与第 9 页例 2。',
  ),
  model: trace(
    'proof',
    t('How much should the estimate move?', '估计值该移动多少？'),
    t('Measurement variance', '测量方差'),
    t(
      'Keep the prediction at 10 with variance 4. Keep the reading at 14. Change the measurement variance while assuming unbiased and uncorrelated errors. Compare the midpoint with the result.',
      '固定预测为 10，误差方差为 4，读数为 14。假设误差无偏且不相关，改变测量方差。比较中点与计算结果。',
    ),
    3,
    [0.0, 0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 16.0, 32.0, 64.0],
    {
      label: t('Measurement gain', '测量增益'),
      tex: String.raw`\frac4{4+@x}`,
      compute: (x) => 4 / (4 + x),
    },
    {
      label: t('Position correction', '位置修正'),
      tex: String.raw`(14-10)\cdot @a`,
      compute: (_x, a) => 4 * a,
    },
    {
      label: t('Updated position', '更新后位置'),
      tex: String.raw`10+@b`,
      compute: (_x, _a, b) => 10 + b,
    },
  ),
} satisfies Review;
