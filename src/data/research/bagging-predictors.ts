import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'bagging-predictors',
  edition: 'UC Berkeley Technical Report 1994',
  question: t(
    'When do a hundred shaky trees make a steady prediction?',
    '一百棵摇摆的树，何时能给出稳定预测？',
  ),
  baseline: t(
    'Change a few examples and the root question of a decision tree may change. An entire branch can then be rebuilt. Bagging turns this sensitivity into a source of different predictions. Train repeatedly on resampled data and combine the answers.',
    '只改几个样本，决策树根节点的问题就可能变化，整条分支随之重建。装袋法利用这种敏感性产生不同预测。在重抽样数据上反复训练，再合并答案。',
  ),
  mechanism: t(
    'Draw B training sets by sampling the original cases with replacement, keeping the original sample size. For a numerical target average predictions. For classification vote on the predicted labels. To understand averaging, suppose numerical errors have common variance σ² and pairwise correlation ρ. The variance of their average includes all B diagonal terms and B(B − 1) covariance terms.',
    '从原始案例有放回抽样，每份保持原样本量，得到 B 份训练集。数值目标取预测平均，分类对预测标签投票。为理解平均，设数值误差的方差同为 σ²，两两相关系数都为 ρ。平均误差的方差包含 B 个对角项与 B(B − 1) 个协方差项。',
  ),
  formula: String.raw`\begin{aligned}\bar f(x)&=\frac1B\sum_{b=1}^B f_b(x)\\\operatorname{Var}(\bar e)&=\frac{B\sigma^2+B(B-1)\rho\sigma^2}{B^2}\\&=\sigma^2\left(\rho+\frac{1-\rho}{B}\right)\end{aligned}`,
  walk: t(
    'Take 25 regressors of unit error variance. At correlation 0 their average has variance 0.04. At correlation 0.6 the same average has variance 0.616. More regressors shrink the independent component, leaving the shared one behind.',
    '取 25 个误差方差为一的回归器。相关为 0，平均后的方差是 0.04。相关为 0.6，同样的平均却有 0.616 的方差。增加回归器缩小独立部分，留下共同部分。',
  ),
  experiment: t(
    'In the report’s Table 1 bagging trees reduces misclassification on all seven tasks. On the synthetic waveform task a single tree has 29.0% error. Table 5.1 repeats the study with different numbers of bootstrap replicates. This is a voting experiment, separate from the variance identity above.',
    '报告表 1 中，装袋树在七项任务上都减少误分类。合成波形任务的单树错误率为 29.0%。表 5.1 用不同自助重抽次数重做研究。这是投票实验，与上面的方差恒等式分开理解。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How many resampled trees make most of the difference?',
      '重抽训练多少棵树就能取得大部分改善？',
    ),
    metric: t('Waveform classification error', '波形分类错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Single tree', '单树'), 29.0],
      [t('10 trees', '10 棵树'), 21.8],
      [t('25 trees', '25 棵树'), 19.5],
      [t('50 trees', '50 棵树'), 19.4],
      [t('100 trees', '100 棵树'), 19.4],
    ],
    pair: [0, 4],
    at: t(
      'Tables 1 and 5.1 of the technical report, waveform experiment',
      '技术报告表 1 和表 5.1，波形实验',
    ),
  },
  interpretation: t(
    'The first 25 trees improve on a single tree by 9.5 points. Increasing from 25 to 100 adds just 0.1 point at the reported precision. A plateau in this experiment is no universal stopping rule.',
    '前 25 棵树比单树改善 9.5 个百分点。从 25 增到 100，按报告精度只再改善 0.1 个点。这个实验的平台期不构成普遍停止规则。',
  ),
  caveat: t(
    'A stable predictor may barely change under resampling. Section 6.4 explains why the original nearest neighbor often dominates many resampled votes. Ensembles also cost more to store and are harder to read as a single rule.',
    '稳定预测器在重抽后可能几乎不变。第 6.4 节解释了为什么原来的最近邻往往仍主导许多重抽投票。集成也需要更多存储，很难像单条规则一样阅读。',
  ),
  next: {
    title: 'Random Forests',
    url: 'https://www.stat.berkeley.edu/~breiman/randomforest2001.pdf',
    guide: 'random-forests',
    where: t(
      'Random Forests, strength and correlation in Section 2',
      '随机森林，第 2 节的强度与相关性',
    ),
    lesson: t(
      'Resampling changes the rows seen by a tree. Sampling features at a node changes the splits it can choose. Follow how both choices affect diversity and individual strength.',
      '重抽改变树看到的样本行。节点抽取特征改变它能选择的划分。可以观察两种选择对多样性与个体强度的影响。',
    ),
  },
  checks: [
    [
      t(
        'If every regressor has the same bias, does averaging remove it?',
        '若每个回归器都有相同偏差，平均能消除它吗？',
      ),
      t(
        'Averaging a common bias leaves it unchanged. Variance can fall while that bias persists.',
        '相同偏差取平均后保持不变。方差可以下降而偏差仍在。',
      ),
    ],
    [
      t(
        'At ρ = 1 how much variance can extra regressors remove?',
        'ρ = 1 时增加回归器能消除多少方差？',
      ),
      t(
        'None under the equal-variance model. All errors move together and the formula returns σ² for any B.',
        '等方差模型下无法消除。所有误差同步变化，任意 B 的结果都是 σ²。',
      ),
    ],
  ],
  locations: t(
    'Technical report, Section 2 and Table 1, Table 5.1 on p. 17 and Section 6.4.',
    '技术报告第 2 节与表 1、第 17 页表 5.1 及第 6.4 节。',
  ),
  model: trace(
    'experiment',
    t('What survives an average of 25 predictions?', '25 个预测平均后还剩什么？'),
    t('Correlation ρ', '相关系数 ρ'),
    t(
      'Every error has unit variance. Give every pair the same nonnegative correlation. Separate the diagonal and covariance terms of the mean.',
      '每个误差的方差为一。每对给相同的非负相关系数。分开计算均值方差的对角项和协方差项。',
    ),
    6,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Covariance sum', '协方差总和'),
      tex: String.raw`25\cdot24\cdot @x`,
      compute: (x) => 25 * 24 * x,
    },
    {
      label: t('Variance of sum', '总和的方差'),
      tex: String.raw`25+@a`,
      compute: (_x, a) => 25 + a,
    },
    {
      label: t('Variance of mean', '均值的方差'),
      tex: String.raw`@b/625`,
      compute: (_x, _a, b) => b / 625,
    },
  ),
} satisfies Review;
