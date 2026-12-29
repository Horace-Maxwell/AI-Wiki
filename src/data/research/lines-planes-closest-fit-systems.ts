import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'lines-planes-closest-fit-systems',
  edition: 'Philosophical Magazine 1901',
  question: t(
    'Which way should you measure the gap from a point to a line?',
    '点离直线有多远，该沿哪个方向量？',
  ),
  baseline: t(
    'A ruler slips equally easily along either axis when you measure two lengths. Fitting a line by counting only vertical misses gives the horizontal measurement a special status. Pearson instead asks for a line or plane that minimizes squared distances measured at right angles.',
    '量两个长度时，尺子沿哪个方向都可能滑动。若拟合直线只算竖直偏差，横轴测量就有了特殊地位。皮尔逊改问，哪条线或哪个平面能让垂直于它的距离平方和最小？',
  ),
  mechanism: t(
    'A best-fitting line can pass through the centroid. In modern notation center each observation to obtain zᵢ and choose a unit direction u. The projection is u times the scalar dot product. Subtract the squared projected length from the total squared length. Minimizing the remainder is equivalent to maximizing the projected scatter, attained along a leading eigenvector.',
    '最佳拟合直线可以经过重心。用现代记号，将每个观测中心化为 zᵢ，选单位方向 u。投影是 u 乘以标量点积。从总长度平方减去投影长度平方。最小化余量等价于最大化投影散布，最大特征值对应的特征向量可达到这一点。',
  ),
  formula: String.raw`\begin{aligned}z_i&=x_i-\bar x,\qquad S=\sum_i z_i z_i^\top\\\sum_i\|z_i-uu^\top z_i\|^2&=\sum_i\|z_i\|^2-u^\top S u\\u_*&\in\arg\max_{\|u\|=1}u^\top S u\end{aligned}`,
  walk: t(
    'For a line through the origin of slope 2, the point (1,5) sits 3 units above the line. The perpendicular distance is 3/√5, about 1.342. Increasing the slope while keeping the same vertical gap makes the perpendicular miss shorter.',
    '过原点斜率为 2 的直线，点 (1,5) 在直线上方 3 个单位。垂距为 3/√5，约 1.342。固定竖直差距，斜率越大，垂距反而越小。',
  ),
  experiment: t(
    'In the first numerical illustration Pearson fits ten points. The perpendicular fit passes through approximately (3.82,3.70) with slope −0.54556. He compares lines minimizing squared vertical and squared horizontal errors. The second example in space describes a vertical discrepancy of about 8.7 but perpendicular distance only 0.1988.',
    '第一个算例中，皮尔逊拟合十个点。垂距拟合线约过 (3.82,3.70)，斜率为 −0.54556。他将它与分别最小化竖直及水平误差平方和的直线比较。第二个空间例子中，竖直偏差约为 8.7，垂距却只有 0.1988。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How far apart are the three fitted directions?', '三条拟合线的方向差多少？'),
    metric: t('Absolute slope', '斜率绝对值'),
    unit: '',
    precision: 4,
    direction: 'neutral',
    rows: [
      [t('Vertical loss', '竖直误差'), 0.5396],
      [t('Perpendicular loss', '垂距误差'), 0.5456],
      [t('Horizontal loss', '水平误差'), 0.5659],
    ],
    pair: [0, 2],
    at: t(
      'Section 7, first example, printed p. 570, descending slopes shown as magnitudes',
      '第 7 节首例，印刷页 570，下降斜率取绝对值',
    ),
  },
  interpretation: t(
    'The middle magnitude lies between the two regression values. Comparing the three raw residual totals as though they were measured in one direction would be misleading. The goal determines which distance is relevant.',
    '中间的斜率绝对值介于两个回归结果之间。若将三种残差总量当成沿同一方向测得再比较，会造成误解。要看哪种距离取决于目标。',
  ),
  caveat: t(
    'The geometry depends on units. Stretching one axis changes the fit. Equal leading eigenvalues allow many equally good directions. If only the response variable is noisy, a predictive regression can be a better match to the question.',
    '几何关系依赖单位。拉伸一根轴就会改变拟合。若最大特征值重复，可能有多个同样好的方向。若只有响应变量带噪，预测回归可能更符合问题。',
  ),
  next: {
    title: 'Reducing the Dimensionality of Data with Neural Networks',
    url: 'https://www.cs.toronto.edu/~hinton/absps/science.pdf',
    guide: 'reducing-dimensionality-data-neural-networks',
    where: t('Reducing the Dimensionality of Data, Figure 2', '数据降维论文，图 2'),
    lesson: t(
      'Compare a linear projection with a nonlinear encoder and decoder. Use a common reconstruction metric and code dimension. The curved surface changes what can be represented in the same space budget.',
      '比较线性投影与非线性编码器和解码器。统一重建指标与编码维数。曲面改变了相同空间预算能表示的内容。',
    ),
  },
  checks: [
    [
      t('Can the perpendicular fit represent a vertical line?', '垂距拟合能表示竖线吗？'),
      t(
        'Yes. A unit direction of (0,1) works without ever computing a finite slope.',
        '可以。单位方向 (0,1) 无需计算有限斜率就能表示它。',
      ),
    ],
    [
      t(
        'When do vertical and perpendicular gaps agree for a nonzero vertical miss?',
        '竖直偏差非零时，何时与垂距相同？',
      ),
      t(
        'For a horizontal line the normal points vertically. For other finite slopes, divide the vertical magnitude by √(1 + slope²).',
        '水平直线的法线正好竖直。其余有限斜率下，要把竖直差的绝对值除以 √(1 + 斜率²)。',
      ),
    ],
  ],
  locations: t(
    'Centroid argument on PDF p. 3, Section 7 and illustrations on PDF pp. 12–14.',
    'PDF 第 3 页重心论证、第 7 节及 PDF 第 12–14 页算例。',
  ),
  model: trace(
    'argument',
    t('How does tilt change the shortest distance?', '倾斜怎样影响最短距离？'),
    t('Slope m', '斜率 m'),
    t(
      'Use y = mx and a point directly 3 units above the line at x = 1. Move the point with the line to keep that vertical gap fixed.',
      '直线为 y = mx。点位于 x = 1 处直线上方 3 个单位。让它随直线移动，保持竖直差不变。',
    ),
    8,
    [-4.0, -3.0, -2.0, -1.0, -0.5, 0.0, 0.5, 1.0, 2.0, 3.0, 4.0],
    {
      label: t('Normal norm squared', '法向量模平方'),
      tex: String.raw`1+@x^2`,
      compute: (x) => 1 + x ** 2,
    },
    {
      label: t('Normal length', '法向量长度'),
      tex: String.raw`\sqrt{@a}`,
      compute: (_x, a) => Math.sqrt(a),
    },
    { label: t('Distance', '垂距'), tex: String.raw`3/@b`, compute: (_x, _a, b) => 3 / b },
  ),
} satisfies Review;
