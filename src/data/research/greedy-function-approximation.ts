import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'greedy-function-approximation',
  edition: 'The Annals of Statistics 2001',
  fullText: 'https://jerryfriedman.su.domains/ftp/trebst.pdf',
  question: t(
    'If a model is wrong today, what exactly should tomorrow’s tree learn?',
    '模型今天错了，下一棵树到底该学什么？',
  ),
  baseline: t(
    'A weak model predicts a house price of 6 when the target is 10. The missing 4 looks like a sensible training label for a helper model. Gradient boosting explains when that idea works and how to extend it to losses where a raw difference is the wrong correction.',
    '弱模型给房子估价 6，目标为 10。差的 4 看起来很适合作为下一个模型的训练标签。梯度提升解释了这个办法何时适用，以及损失需要其他修正方向时该怎么推广。',
  ),
  mechanism: t(
    'View predictions F(xᵢ) as adjustable coordinates. Compute the negative derivative of loss at each training point. Fit a simple learner h to these pseudo-residuals, choose a step ρ along the fitted direction and multiply it by a shrinkage factor ν. With a tree one can choose a separate correction for each leaf.',
    '把各训练点的预测 F(xᵢ) 看作可调坐标。逐点计算损失的负导数。用简单学习器 h 拟合这些伪残差，沿拟合方向选择步长 ρ，再乘收缩因子 ν。若用树，各叶还可分别选择修正量。',
  ),
  formula: String.raw`\begin{aligned}r_{im}&=-\left.\partial_f L(y_i,f)\right|_{f=F_{m-1}(x_i)}\\\rho_m&=\arg\min_\rho\sum_i L(y_i,F_{m-1}(x_i)+\rho h_m(x_i))\\F_m&=F_{m-1}+\nu\rho_mh_m\end{aligned}`,
  walk: t(
    'For half squared error the negative derivative is the residual. In one leaf let residuals be 4, 2 and −3. Their mean is 1. With ν = 0.25 a prediction of 6 becomes 6.25. For absolute loss the optimal constant correction is a median, here 2.',
    '平方误差带二分之一系数时，负导数就是残差。一个叶子的残差为 4、2、−3，均值为 1。ν = 0.25 时预测从 6 变为 6.25。若用绝对损失，最优常数修正为中位数，这里是 2。',
  ),
  experiment: t(
    'Section 5 varies the step size in a simulation. For least-squares TreeBoost, Table 1 reports the best iteration together with lack of fit, measured by average absolute error relative to the optimal constant solution. At full steps the minimum occurs at 15 terms. At ν = 0.125 it occurs at 146.',
    '第 5 节的模拟改变步长。表 1 针对最小二乘 TreeBoost 报告最佳迭代位置与失拟度，后者用相对于最佳常数解的平均绝对误差衡量。完整步长在第 15 项达到最低。ν = 0.125 时要到第 146 项。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much do smaller updates improve the best fit?', '缩小更新能让最佳拟合改善多少？'),
    metric: t('Minimum relative lack of fit', '最低相对失拟度'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('ν = 1', 'ν = 1'), 0.48],
      [t('ν = 0.5', 'ν = 0.5'), 0.4],
      [t('ν = 0.25', 'ν = 0.25'), 0.34],
      [t('ν = 0.125', 'ν = 0.125'), 0.32],
      [t('ν = 0.06', 'ν = 0.06'), 0.32],
      [t('ν = 0.03', 'ν = 0.03'), 0.32],
    ],
    pair: [0, 5],
    at: t(
      'Section 5, Table 1, LS TreeBoost at each setting’s best iteration',
      '第 5 节表 1，最小二乘 TreeBoost，各设置取最佳迭代',
    ),
  },
  interpretation: t(
    'Reducing the step from 1 to 0.125 cuts the displayed error by one third. At 0.03 the minimum still rounds to 0.32 but takes 855 terms. The chart is a comparison of tuned stopping points.',
    '步长从 1 降到 0.125，显示误差减少三分之一。0.03 的最小值取整后仍是 0.32，却用了 855 项。图中比较的是各自调过的停止位置。',
  ),
  caveat: t(
    'Selecting a stopping point on test data would bias the estimate. Use a validation sample. Squared loss can also chase extreme errors. Section 6.2 compares more robust losses under heavy-tailed noise.',
    '在测试集挑停止位置会带来偏差，应另用验证样本。平方损失还可能追逐极端误差。第 6.2 节比较了重尾噪声下更稳健的损失。',
  ),
  next: {
    title: 'A Decision-Theoretic Generalization of On-Line Learning and an Application to Boosting',
    url: 'https://www.schapire.net/papers/FreundSc95.pdf',
    guide: 'decision-theoretic-generalization-line-learning',
    where: t('AdaBoost, Figure 2 and Theorem 6', 'AdaBoost 的图 2 与定理 6'),
    lesson: t(
      'Watch the emphasis on difficult examples emerge from the derivative of an exponential loss. A different loss changes which errors receive the largest next correction.',
      '观察指数损失的导数怎样突出困难样本。换一种损失，下一步获得最大修正的错误也可能改变。',
    ),
  },
  checks: [
    [
      t('Why can a positive residual receive a negative update?', '正残差为何也可能收到负更新？'),
      t(
        'A tree fits a shared value within a leaf. Other points can pull its mean correction below zero.',
        '同一叶子的预测值共享。其他点可能将平均修正拉到零以下。',
      ),
    ],
    [
      t(
        'If ν is halved, is twice as many trees exactly equivalent?',
        'ν 减半，树数翻倍就完全等价吗？',
      ),
      t(
        'No. Each update changes the residuals used to choose the next tree. The path itself can change.',
        '不等价。每次更新都改变选择下一棵树所用的残差。整条路径都可能改变。',
      ),
    ],
  ],
  locations: t(
    'Gradient boosting algorithm, Equation 34, Section 5 Table 1 and the noise comparison in Section 6.2.',
    '梯度提升算法、公式 34、第 5 节表 1 与第 6.2 节的噪声比较。',
  ),
  model: trace(
    'experiment',
    t(
      'Can an outlier change the whole leaf’s direction?',
      '一个离群值能改变整片叶子的更新方向吗？',
    ),
    t('Third residual', '第三项残差'),
    t(
      'One squared-loss leaf has residuals 4, 2 and x. The current prediction is 6 and shrinkage is 0.25. Change the third residual.',
      '一个平方损失叶子的残差为 4、2 与 x。当前预测为 6，收缩系数 0.25。改变第三项残差。',
    ),
    5,
    [-18.0, -12.0, -9.0, -6.0, -4.0, -3.0, -2.0, 0.0, 2.0, 4.0, 6.0, 12.0],
    {
      label: t('Mean residual', '残差均值'),
      tex: String.raw`(6+@x)/3`,
      compute: (x) => (6 + x) / 3,
    },
    {
      label: t('Applied step', '实际步长'),
      tex: String.raw`0.25\cdot @a`,
      compute: (_x, a) => 0.25 * a,
    },
    { label: t('New prediction', '新预测'), tex: String.raw`6+@b`, compute: (_x, _a, b) => 6 + b },
  ),
} satisfies Review;
