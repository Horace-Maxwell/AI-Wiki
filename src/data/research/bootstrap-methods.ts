import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'bootstrap-methods',
  edition: 'The Annals of Statistics 1979',
  fullText:
    'https://projecteuclid.org/journals/annals-of-statistics/volume-7/issue-1/Bootstrap-Methods-Another-Look-at-the-Jackknife/10.1214/aos/1176344552.pdf',
  question: t(
    'How can one sample stand in for repeated experiments?',
    '只有一份样本，怎么模拟重复实验？',
  ),
  baseline: t(
    'You estimate the median delivery time from a small sample. If different deliveries had arrived on your desk, how far might the median move? The bootstrap builds a substitute population from the observations themselves and repeats the calculation on samples drawn from it.',
    '从一小批记录估计送达时间的中位数。若拿到另一批订单，中位数会变多少？自助法用手头观测构造替代总体，再从中抽样反复计算。',
  ),
  mechanism: t(
    'For n independent and identically distributed observations, put mass 1/n on each recorded value, including repeats. Draw n times with replacement. Recompute the statistic T for each resample. For B independent resamples, their sample standard deviation estimates the conditional spread of T under the empirical distribution.',
    '对 n 个独立同分布观测，每条记录分配 1/n 的质量，重复值也照计。有放回地抽 n 次。每次重抽样都重新计算统计量 T。做 B 次独立重抽后，这些结果的样本标准差估计 T 在经验分布下的条件波动。',
  ),
  formula: String.raw`\begin{aligned}\hat F_n&=\frac1n\sum_i\delta_{x_i},\quad X_i^*\sim\hat F_n\\\widehat{\rm SE}_*&=\sqrt{\frac{\sum_{b=1}^B(T_b^*-\bar T^*)^2}{B-1}}\\P(\text{one record absent})&=(1-1/n)^n\end{aligned}`,
  walk: t(
    'For records (2,4,9), the original median is 4. A resample (2,2,9) has median 2 and (4,9,9) has median 9. A particular record is absent with probability (2/3)³ = 8/27. Sampling all three without replacement could never change this median.',
    '原记录 (2,4,9) 的中位数是 4。重抽 (2,2,9) 得中位数 2，重抽 (4,9,9) 得 9。指定记录缺席的概率是 (2/3)³ = 8/27。若不放回地抽完三条，中位数永远不变。',
  ),
  experiment: t(
    'In Section 3, samples of size 13 come from a standard normal distribution. Table 1 reports mean estimates of a scaled absolute median error of 1.09 for the ordinary method and 1.01 for its symmetrized version, against a target of 0.95. Section 4 instead estimates how much training error understates true classification error with ten examples per group.',
    '第 3 节从标准正态抽取大小为 13 的样本。表 1 的缩放中位数绝对误差估计，普通方法平均 1.09，对称化版本平均 1.01，目标为 0.95。第 4 节转而考察每组十个样本时训练错误率低估真实分类错误率多少。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much did the optimism estimate vary across trials?',
      '乐观偏差的估计在各轮之间波动多大？',
    ),
    metric: t('Standard deviation of estimated bias', '估计偏差的标准差'),
    unit: '',
    precision: 3,
    direction: 'lower',
    rows: [
      [t('Cross-validation', '交叉验证'), 0.078],
      [t('Bootstrap', '自助法'), 0.026],
    ],
    pair: [0, 1],
    at: t(
      'Section 4, discussion of Table 2, two groups of ten. Target is error-rate bias.',
      '第 4 节表 2 讨论，两组各十个。目标为错误率偏差。',
    ),
  },
  interpretation: t(
    'The bootstrap bias estimate averages 0.057 against the simulated target 0.062. Its standard deviation is one third of the cross-validation estimate’s in this setting. The chart measures variability of a correction, which differs from the error rate itself.',
    '自助偏差估计平均 0.057，模拟目标为 0.062。该设置下，它的标准差为交叉验证估计的三分之一。图中衡量校正量的波动，与错误率本身不同。',
  ),
  caveat: t(
    'More resamples reduce simulation noise without adding independent observations. The empirical distribution cannot show an unseen tail. Dependent data need a resampling unit that respects their structure.',
    '增加重抽次数能减少模拟噪声，却没有增加独立观测。经验分布无法展示从未见过的尾部。相关数据需要符合依赖结构的重抽单位。',
  ),
  next: {
    title: 'Bagging Predictors',
    url: 'https://www.stat.berkeley.edu/~breiman/bagging.pdf',
    guide: 'bagging-predictors',
    where: t(
      'Bagging Predictors, bootstrap replicates in Section 2 and Table 5.1',
      '装袋预测，第 2 节的自助重抽与表 5.1',
    ),
    lesson: t(
      'The resampling step is shared. Efron studies how a statistic varies. Bagging averages predictions from fitted models to change the predictor itself.',
      '两者共用重抽步骤。Efron 研究统计量怎样变化。装袋法将拟合出的模型预测汇总，改变预测器本身。',
    ),
  },
  checks: [
    [
      t(
        'Is a resample of size n guaranteed to contain n distinct records?',
        '大小为 n 的重抽样一定有 n 条不同记录吗？',
      ),
      t(
        'No. Each draw can repeat an earlier index. Even equal observed values can correspond to distinct records.',
        '不一定。每次抽取都可能重复之前的下标。数值相同也可能来自不同记录。',
      ),
    ],
    [
      t('Can a million resamples fix a biased sampling frame?', '重抽一百万次能修复抽样框偏差吗？'),
      t(
        'They repeat the distribution represented by the observed sample. Missing populations remain missing.',
        '它们反复使用已观测样本代表的分布。缺失的群体仍然缺失。',
      ),
    ],
  ],
  locations: t(
    'Section 3, Equation 3.12 and Table 1, Section 4 and the Table 2 discussion on PDF p. 12.',
    '第 3 节公式 3.12 与表 1、第 4 节及 PDF 第 12 页表 2 讨论。',
  ),
  model: trace(
    'experiment',
    t('How many original records appear at least once?', '至少出现一次的原始记录有几条？'),
    t('Records n', '记录数 n'),
    t(
      'Draw n times from n labeled records with replacement. Sum the inclusion probabilities to obtain the expected count of distinct indices.',
      '从 n 条带编号的记录有放回抽 n 次。把入样概率相加，得到不同下标数的期望。',
    ),
    1,
    [2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 13.0, 20.0, 30.0, 50.0, 100.0],
    {
      label: t('Miss in one draw', '一次未抽中'),
      tex: String.raw`1-1/@x`,
      compute: (x) => 1 - 1 / x,
    },
    {
      label: t('Absent throughout', '全程缺席'),
      tex: String.raw`@a^{@x}`,
      compute: (x, a) => a ** x,
    },
    {
      label: t('Expected distinct', '不同记录期望数'),
      tex: String.raw`@x(1-@b)`,
      compute: (x, _a, b) => x * (1 - b),
    },
  ),
} satisfies Review;
