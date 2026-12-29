import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'random-forests',
  edition: 'Machine Learning 2001',
  question: t('Why let a tree ignore the strongest feature?', '为什么有意让树看不到最强特征？'),
  baseline: t(
    'If one column supplies an easy first split, many bootstrap trees may begin with the same question. Their mistakes can then line up. Random forests restrict which features compete at each node. A slightly weaker tree can help if its errors differ from those of the rest.',
    '若有一列特别容易用来做首次分裂，许多自助采样树可能都从同一问题开始，犯错也容易一致。随机森林限制每个节点上参与竞争的特征。如果错误与其他树不同，稍弱的树也能帮上忙。',
  ),
  mechanism: t(
    'For each tree draw a bootstrap sample of training rows. At every split draw F candidate columns from M without replacement and optimize among them. A classification forest votes. For a labeled case, subtract the strongest rival’s vote share from the correct class share to get a margin. Rows omitted by a tree can provide out-of-bag predictions.',
    '每棵树从训练行中有放回抽样。每次分裂从 M 列中不放回抽 F 个候选，在这些列里择优。分类森林用投票。对有标签案例，用正确类票数占比减去最强对手的占比得到间隔。某棵树没抽到的行可用于袋外预测。',
  ),
  formula: String.raw`\begin{aligned}v_c(x)&=\frac1B\sum_{b=1}^{B}\mathbf1[h_b(x)=c]\\{\rm margin}(x,y)&=v_y(x)-\max_{c\ne y}v_c(x)\\P(\text{named feature offered})&=F/M\end{aligned}`,
  walk: t(
    'Suppose 100 trees cast 45, 35 and 20 votes. If the first class is correct, the margin is 0.10. It wins without an absolute majority. When 4 out of 20 columns are offered, the strongest column is available at a given node with probability 0.2.',
    '假设 100 棵树分别投出 45、35、20 票。若第一类正确，间隔为 0.10。它没过半也能获胜。每次从 20 列抽 4 列，最强列在给定节点可用的概率为 0.2。',
  ),
  experiment: t(
    'Table 2 compares 100-tree Forest-RI with 50-tree AdaBoost. The selection column chooses a candidate-feature setting by out-of-bag error. The single-input column always offers one feature per split. In the zip-code timing discussion the latter takes 4.0 minutes on the reported 250 MHz machine versus nearly three hours for boosting.',
    '表 2 比较 100 棵树的 Forest-RI 和 50 棵树的 AdaBoost。选择列按袋外错误挑选候选特征数。单输入列每次分裂只提供一个特征。邮编计时讨论中，后者在所报 250 MHz 机器上用 4.0 分钟，提升法则接近三小时。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'What accuracy accompanies the fast single-input run?',
      '单输入的快速方案准确度如何？',
    ),
    metric: t('Zip-code test error', '邮编测试错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Forest-RI · F = 1', 'Forest-RI · F = 1'), 7.8],
      [t('Forest-RI · selected', 'Forest-RI · 选择后'), 6.3],
      [t('AdaBoost', 'AdaBoost'), 6.2],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, zip-code row, first three test error columns',
      '表 2，邮编行，前三个测试错误率列',
    ),
  },
  interpretation: t(
    'Single-input Forest-RI trails boosting by 1.6 points. Out-of-bag selection narrows the gap to 0.1. The adjacent 20.6% number estimates errors of individual trees on omitted rows and belongs outside this test comparison.',
    '单输入 Forest-RI 落后提升法 1.6 个百分点。经袋外选择，差距缩小至 0.1 个点。旁边的 20.6% 是各棵树在未抽中样本上的误差估计，不属于这组测试比较。',
  ),
  caveat: t(
    'A low correlation alone cannot rescue trees with no signal. Theoretical strength and correlation concern a distribution over examples, not just agreement on one input. Measured runtime depends on implementation and hardware.',
    '若树没有信号，光靠低相关性无法挽救。理论中的强度与相关性针对样本分布，并非只看某个输入上的一致程度。实测耗时依赖实现和硬件。',
  ),
  next: {
    title: 'Bagging Predictors',
    url: 'https://www.stat.berkeley.edu/~breiman/bagging.pdf',
    guide: 'bagging-predictors',
    where: t(
      'Bagging Predictors, Section 2 and the waveform experiment',
      '装袋预测，第 2 节与波形实验',
    ),
    lesson: t(
      'Bagging perturbs the training rows. Random forests also perturb the feature list repeatedly inside the tree. Check which source of diversity remains when every column is allowed.',
      '装袋法改变训练行。随机森林还在树内反复改变特征列表。可以检查当所有列都可用时，还剩哪种多样性来源。',
    ),
  },
  checks: [
    [
      t(
        'Is a negative margin possible even if the correct class gets many votes?',
        '正确类票很多，间隔仍可能是负数吗？',
      ),
      t(
        'Yes. One rival only needs a larger share. With votes 45, 50 and 5 the first class has margin −0.05.',
        '可以。只要有一个对手占比更高。若票数为 45、50、5，第一类间隔就是 −0.05。',
      ),
    ],
    [
      t(
        'Does offering a column mean the tree must split on it?',
        '某列进入候选就一定被用来分裂吗？',
      ),
      t(
        'Only if it is selected by the split criterion. Being available and winning the competition are separate events.',
        '只有分裂准则选中它才会使用。进入候选和最终胜出是两件事。',
      ),
    ],
  ],
  locations: t(
    'Sections 2 and 4, the Table 2 header on p. 10 and zip-code row and timing on p. 11.',
    '第 2、4 节，第 10 页表 2 表头与第 11 页邮编行及计时。',
  ),
  model: trace(
    'experiment',
    t('How often does a feature get a chance?', '一列特征有多少机会进入候选？'),
    t('Candidates F', '候选个数 F'),
    t(
      'Each of three nodes independently draws F of 20 features uniformly. Compute the chance that one particular feature is offered at least once. Do not assume it wins.',
      '三个节点各自独立地从 20 个特征中均匀抽取 F 个。计算指定特征至少一次进入候选的概率。无须假设它能胜出。',
    ),
    3,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0],
    { label: t('Miss once', '一次未入选'), tex: String.raw`1-@x/20`, compute: (x) => 1 - x / 20 },
    {
      label: t('Miss all three', '三次都未入选'),
      tex: String.raw`@a^3`,
      compute: (_x, a) => a ** 3,
    },
    {
      label: t('Offered at least once', '至少一次入选'),
      tex: String.raw`1-@b`,
      compute: (_x, _a, b) => 1 - b,
    },
  ),
} satisfies Review;
