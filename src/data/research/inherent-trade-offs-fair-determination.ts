import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'inherent-trade-offs-fair-determination',
  edition: 'arXiv 1609.05807v2',
  fullText: 'https://arxiv.org/pdf/1609.05807v2',
  question: t(
    'Why can three reasonable score checks contradict one another?',
    '三项听来都合理的分数检查为什么会互相矛盾？',
  ),
  baseline: t(
    'A score of 0.7 should mean about seven positives in ten cases with that score in each group. That is calibration. Now also ask that actual positives receive the same average score across groups, and that actual negatives do too. What happens if the groups have different positive fractions?',
    '分数 0.7 应表示每组里拿到这个分数的人约十有七个是正例。这叫校准。再要求各组实际正例的平均得分相等，实际负例的平均得分也相等。如果两组的正例比例不同会怎样？',
  ),
  mechanism: t(
    'Let S lie between 0 and 1 and Y be binary. For a group g containing both classes let π be its positive fraction. Calibration in each occupied score bin gives mean score π by averaging over bins. The two balance rules make the positive and negative conditional means shared constants α and β. Averaging over outcomes instead must give that same mean.',
    '设分数 S 在 0 到 1 之间，Y 是二元结果。对两类都有的群体 g，用 π 表示正例比例。每个非空分箱都校准，按箱平均就得到全组平均分 π。两项平衡要求让正例和负例的条件均值成为各组共用的常数 α、β。改为按结果平均，必须得到相同的均值。',
  ),
  formula: String.raw`\begin{aligned}\mathbb E[S\mid g]&=\pi_g\\&=\pi_g\alpha+(1-\pi_g)\beta\\(\pi_1-\pi_2)(1-\alpha+\beta)&=0\end{aligned}`,
  walk: t(
    'Take α = 0.8 and β = 0.2. A group with π = 0.25 would receive mean score 0.35. A group with π = 0.75 would receive 0.65. The first mean is too high by 0.1 and the second too low by 0.1. If the groups are equally large the aggregate discrepancy vanishes.',
    '取 α = 0.8、β = 0.2。π = 0.25 的组平均会得 0.35，π = 0.75 的组会得 0.65。第一组偏高 0.1，第二组偏低 0.1。若两组一样大，总体偏差正好抵消。',
  ),
  experiment: t(
    'Subtract the two equations for the groups. Unequal positive fractions force α − β = 1. Since both means lie in [0,1], the only choice is α = 1 and β = 0. Bounded scores achieving those extreme means are perfect almost surely. Theorem 1.1 gives the two exceptions. Theorem 1.2 treats approximate satisfaction with corresponding approximate exceptions.',
    '把两组的等式相减。正例比例不同，就必须有 α − β = 1。两个均值都在 [0,1] 内，唯一选择是 α = 1、β = 0。有界分数达到这样的极端均值，就几乎必然完美预测。定理 1.1 给出两种例外。定理 1.2 讨论近似满足时对应的近似例外。',
  ),
  comparison: {
    kind: 'example',
    title: t('Where does the necessary mean condition fail?', '必要的均值条件在哪里不成立？'),
    metric: t('Mean score minus positive fraction', '平均分减正例比例'),
    unit: '',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('π = 0.1', 'π = 0.1'), 0.16],
      [t('π = 0.25', 'π = 0.25'), 0.1],
      [t('π = 0.5', 'π = 0.5'), 0.0],
      [t('π = 0.75', 'π = 0.75'), -0.1],
      [t('π = 0.9', 'π = 0.9'), -0.16],
    ],
    pair: [0, 4],
    at: t(
      'Illustrative balanced means α = 0.8 and β = 0.2, without assuming calibration',
      '示意取平衡均值 α = 0.8、β = 0.2，不预设已校准',
    ),
  },
  interpretation: t(
    'Only the middle point has zero mean discrepancy. Even there calibration can fail within individual bins. A correct mean is necessary and too weak to certify the full condition.',
    '只有中点的均值偏差为零。即便在那里，各个分箱内部仍可能失准。均值正确是必要条件，单靠它无法证明完整校准。',
  ),
  caveat: t(
    'This is a compatibility theorem about named conditions. It cannot select the most defensible rule, establish the reliability of the labels or identify why the positive rates differ. Changing the rule changes the theorem’s applicability.',
    '这是针对特定条件的相容性定理。它不能替人选出最合理的规则，不能证明标签可靠，也不能解释正例率不同的原因。改了规则，就得重新判断定理是否适用。',
  ),
  next: {
    title: 'Equality of Opportunity in Supervised Learning',
    url: 'https://arxiv.org/pdf/1610.02413v1',
    guide: 'equality-opportunity-supervised-learning',
    where: t('Equality of Opportunity, Definitions 2.1–2.2', '《机会均等》定义 2.1–2.2'),
    lesson: t(
      'For binary decisions the positive and negative conditional means become true and false positive rates. For real-valued scores those averages contain no threshold choice. Keep the score and decision versions distinct.',
      '二元决定下，正负类条件均值就是真正率和假正率。实数分数的平均值则不指定阈值。须分清分数版和决策版。',
    ),
  },
  checks: [
    [
      t(
        'If both groups have the same base rate, is a useful score guaranteed?',
        '两组基础率相同，就保证有用的分数吗？',
      ),
      t(
        'A constant score equal to that shared rate passes all three tests and gives no ranking within either group. Compatibility says little about usefulness.',
        '把所有分数都设为共同基础率即可通过三项检查，却完全排不出组内次序。相容性本身很少说明用途。',
      ),
    ],
    [
      t(
        'How can the aggregate look right when both groups are wrong?',
        '为什么两组都不准，总体看起来却对？',
      ),
      t(
        'The signed errors can cancel. Report within-group bin counts and outcome frequencies alongside any pooled average.',
        '带符号的误差会抵消。汇总平均值之外，还应报告各组分箱计数和结果频率。',
      ),
    ],
  ],
  locations: t(
    'Conditions A–C on p. 4, Theorems 1.1 and 1.2 on pp. 5–6.',
    '第 4 页条件 A–C、第 5–6 页定理 1.1 与 1.2。',
  ),
  model: trace(
    'proof',
    t('Which base rate fits these average scores?', '哪个基础率能和这对均分相容？'),
    t('Positive fraction', '正例比例'),
    t(
      'Fix the conditional means at 0.8 and 0.2. Slide the positive fraction and compare the implied group mean with the mean required by calibration.',
      '把条件均值固定在 0.8 和 0.2。移动正例比例，把推算的全组均分与校准要求的均分比较。',
    ),
    3,
    [0.05, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 0.95],
    {
      label: t('Positive contribution', '正例贡献'),
      tex: String.raw`0.8\cdot @x`,
      compute: (x) => 0.8 * x,
    },
    {
      label: t('Implied mean', '推算均值'),
      tex: String.raw`@a+0.2(1-@x)`,
      compute: (x, a) => a + 0.2 * (1 - x),
    },
    {
      label: t('Mean discrepancy', '均值偏差'),
      tex: String.raw`@b-@x`,
      compute: (x, _a, b) => b - x,
    },
  ),
} satisfies Review;
