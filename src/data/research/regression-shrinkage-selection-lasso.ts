import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'regression-shrinkage-selection-lasso',
  edition: 'Journal of the Royal Statistical Society: Series B 1996',
  fullText: 'https://faculty.cc.gatech.edu/~isbell/reading/papers/lasso.pdf',
  question: t(
    'Why does a penalty sometimes make a coefficient exactly zero?',
    '为什么加一项惩罚能把系数恰好压到零？',
  ),
  baseline: t(
    'A regression can spread small weights over many variables, making a short explanation hard to find. The lasso limits the total absolute size of coefficients. Its penalty has a corner at zero. That corner lets a range of weak signals share exactly the same fitted value, zero.',
    '回归可能给很多变量分配小权重，很难得到简短解释。套索回归限制系数绝对值之和。惩罚项在零点有个尖角，因而一整段弱信号的拟合系数都可以恰好为零。',
  ),
  mechanism: t(
    'Center the data and leave any intercept unpenalized. In a penalized form minimize half the squared residual norm plus λ times the L1 norm. For orthonormal columns let z be the ordinary least-squares coefficient. Away from zero the penalty derivative is plus or minus λ. At zero its subgradient covers the interval between them, yielding soft thresholding.',
    '数据中心化，截距不受惩罚。惩罚形式最小化残差平方和的一半加 λ 倍 L1 范数。若列正交归一，记普通最小二乘系数为 z。非零处惩罚导数为正负 λ。零点的次梯度覆盖两者之间的区间，于是得到软阈值。',
  ),
  formula: String.raw`\begin{aligned}\hat\beta&=\arg\min_\beta\tfrac12\|y-X\beta\|_2^2+\lambda\|\beta\|_1\\X^\top X&=I,\quad z_j=X_j^\top y\\\hat\beta_j&=\operatorname{sign}(z_j)\max(|z_j|-\lambda,0)\end{aligned}`,
  walk: t(
    'For z = (3,−1.2,0.4) and λ = 1, the solution is (2,−0.2,0). Each large coordinate loses the same amount of magnitude. A quadratic ridge penalty would instead multiply each coordinate by a common positive factor in this design.',
    '取 z = (3,−1.2,0.4)、λ = 1，解为 (2,−0.2,0)。各大坐标的幅度都减去同一个量。在这种设计下，岭回归的二次惩罚则会将每个坐标乘同一个正因子。',
  ),
  experiment: t(
    'In the first simulation, the selected model contains all three true predictors 95.5% of the time but selects exactly those three only 2.5% of the time. Table 6 changes the setting. All eight coefficients are 0.85. Compare reported median mean-squared errors across simulation trials.',
    '第一组模拟中，所选模型有 95.5% 的时候包含全部三个真变量，却只有 2.5% 的时候恰好只选它们。表 6 改了设定，八个系数均为 0.85。比较模拟各轮均方误差的中位数。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What if all eight variables matter?', '如果八个变量都有用呢？'),
    metric: t('Median mean-squared error', '均方误差中位数'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Least squares', '最小二乘'), 6.5],
      [t('Lasso · CV', '套索 · 交叉验证'), 5.3],
      [t('Lasso · GCV', '套索 · 广义交叉验证'), 4.87],
      [t('Ridge', '岭回归'), 2.3],
    ],
    pair: [0, 3],
    at: t(
      'Table 6, Example 2, simulation median, selected tuning procedures',
      '表 6，例 2，模拟中位数，选取部分调参方法',
    ),
  },
  interpretation: t(
    'Ridge beats the displayed generalized-cross-validation lasso by 2.57 error units. A preference for sparse answers can be costly when many small signals contribute together.',
    '岭回归的误差比图中广义交叉验证套索低 2.57。许多小信号共同起作用时，偏爱稀疏解可能要付代价。',
  ),
  caveat: t(
    'With correlated features the scalar rule cannot generally be applied to marginal coefficients all at once. Rescaling a column changes the effective penalty. Selection, prediction and identifying causes are distinct goals.',
    '特征相关时，一般不能对各边际系数同时套用标量公式。缩放某一列会改变实际惩罚。选变量、做预测与识别原因是不同目标。',
  ),
  next: {
    title: 'Support-Vector Networks',
    url: 'https://homepages.math.uic.edu/~lreyzin/papers/cortes95.pdf',
    guide: 'support-vector-networks',
    where: t('Support-vector networks, the dual representation', '支持向量网络，对偶表示'),
    lesson: t(
      'An L1 regression penalty can remove input variables. A support vector classifier may remove training examples from its decision sum. Compare what remains expensive at prediction time.',
      'L1 回归惩罚可以去掉输入变量。支持向量分类器能让一些训练样本不再参与决策和式。可以对照预测时还需要哪些开销。',
    ),
  },
  checks: [
    [
      t('Why is the solution zero at exactly the threshold?', '恰好等于阈值时解为何是零？'),
      t(
        'The residual derivative is canceled by an endpoint of the subgradient interval. The positive-part expression also gives zero.',
        '残差导数可由次梯度区间的端点抵消。取正部的公式也得到零。',
      ),
    ],
    [
      t(
        'Does retaining all true predictors imply perfect selection?',
        '保留全部真实预测变量意味着选得完全正确吗？',
      ),
      t(
        'No. Extra irrelevant predictors may also be retained. Inclusion and exact recovery count different outcomes.',
        '不一定。无关变量也可能一起留下。包含和精确恢复统计不同结果。',
      ),
    ],
  ],
  locations: t(
    'The orthogonal design discussion, Sections 7.2–7.3 and Table 6 on printed p. 282.',
    '正交设计讨论、第 7.2–7.3 节与印刷页 282 的表 6。',
  ),
  model: trace(
    'experiment',
    t('Where is the flat region in soft thresholding?', '软阈值的平坦区域在哪？'),
    t('Least-squares value', '最小二乘值'),
    t(
      'Use one orthonormal coordinate, λ = 1 and the half-squared loss convention. Move the unpenalized estimate through both signs.',
      '取一个正交归一坐标，λ = 1，平方损失带二分之一系数。让无惩罚估计穿过正负两侧。',
    ),
    3,
    [-3.0, -2.0, -1.5, -1.2, -1.0, -0.5, 0.0, 0.5, 1.0, 1.2, 1.5, 2.0, 3.0],
    {
      label: t('Magnitude', '幅度'),
      tex: String.raw`\lvert @x\rvert`,
      compute: (x) => Math.abs(x),
    },
    {
      label: t('After threshold', '阈值后幅度'),
      tex: String.raw`\max(0,@a-1)`,
      compute: (_x, a) => Math.max(0, a - 1),
    },
    {
      label: t('Signed coefficient', '带符号系数'),
      tex: String.raw`\begin{cases}-@b&@x<0\\@b&@x\ge0\end{cases}`,
      compute: (x, _a, b) => (x < 0 ? -b : b),
    },
  ),
} satisfies Review;
