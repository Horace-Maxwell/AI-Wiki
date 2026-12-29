import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'equality-opportunity-supervised-learning',
  edition: 'NeurIPS 2016 · arXiv 1610.02413v1',
  fullText: 'https://arxiv.org/pdf/1610.02413v1',
  question: t(
    'Can equal chances among qualified applicants produce unequal overall selection rates?',
    '符合条件者的机会一样，总入选率还会不同吗？',
  ),
  baseline: t(
    'Two programs can accept the same share of qualified applicants while their overall acceptance rates differ. The missing piece is the denominator. Do we count everyone, only those with a positive outcome, or those with a negative outcome as well but separately?',
    '两个项目录取合格申请者的比例一样，总录取率却能不同。关键在分母。要统计所有人，只看真正例，还是也单独检查真负例？',
  ),
  mechanism: t(
    'Write A for group, Y for recorded outcome and D for the decision. Equal opportunity asks for equal true positive rates t across groups. Equalized odds also requires equal false positive rates f. If π is the positive fraction within a group, its selection rate mixes these two rates. Matching the mixture alone is demographic parity.',
    '用 A 表示群体，Y 表示记录的结果，D 表示决定。机会均等要求各组真正率 t 相等。均等化赔率还要求假正率 f 相等。若组内正例比例为 π，总入选率就是这两种比率的混合。只要求混合后的比率相等称为人口统计均等。',
  ),
  formula: String.raw`\begin{aligned}t_a&=P(D=1\mid Y=1,A=a)\\f_a&=P(D=1\mid Y=0,A=a)\\P(D=1\mid A=a)&=\pi_a t_a+(1-\pi_a)f_a\end{aligned}`,
  walk: t(
    'Both groups have t = 0.8 and f = 0.2. With positive fractions 0.75 and 0.25 the overall selection rates are 0.65 and 0.35. Both conditional tests pass. The overall gap is 30 percentage points.',
    '两组都满足 t = 0.8、f = 0.2。正例比例分别是 0.75 和 0.25 时，总入选率为 0.65 和 0.35。两项条件检验都通过，总体差距仍达 30 个百分点。',
  ),
  experiment: t(
    'A threshold traces a point in false-positive and true-positive space. Randomizing between rules produces convex combinations of such points. This lets the authors search for a common feasible operating point for equalized odds. Their FICO illustration uses default on any recorded account as the outcome and an assumed 82% non-default break-even rate.',
    '阈值在假正率和真正率平面上对应一个点。随机选用两条规则可以得到两点的凸组合。作者据此为均等化赔率寻找各组共同可行的工作点。FICO 示例用任一已记录账户是否违约作结果，假设收支平衡所需的不违约率为 82%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much of the modeled maximum remained?', '模型中的最高收益保留了多少？'),
    metric: t('Profit as a share of unconstrained maximum', '相对无约束最高收益的比例'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Shared threshold', '统一阈值'), 99.3],
      [t('Equal opportunity', '机会均等'), 92.8],
      [t('Equalized odds', '均等化赔率'), 80.2],
      [t('Demographic parity', '人口统计均等'), 69.8],
    ],
    pair: [0, 3],
    at: t(
      'Section 7, Figure 11 discussion at the assumed 82% breakpoint',
      '第 7 节图 11 讨论，假设收支平衡点为 82%',
    ),
  },
  interpretation: t(
    'The first two settings differ by 6.5 percentage points of the modeled maximum. That quantity measures the study’s profit objective. It does not measure a change in social welfare or prove that one rule is ethically preferred.',
    '前两项相差模拟最高收益的 6.5 个百分点。这个量衡量研究设定的收益目标，无法衡量社会福利变化，也不能证明哪条规则在伦理上更可取。',
  ),
  caveat: t(
    'Recorded outcomes can reflect past selection and unequal measurement. Any-account default differs from default on an individual new loan. A group-conditioned rule also needs group information at decision time. This example provides no recommendation for individual decisions.',
    '记录结果可能反映过去的筛选和不均等的测量。任一账户违约和某笔新贷款违约并非同一个结果。按组决策还需要当时知道组别。这个例子不提供个人决策建议。',
  ),
  next: {
    title: 'Inherent Trade-Offs in the Fair Determination of Risk Scores',
    url: 'https://arxiv.org/pdf/1609.05807v2',
    guide: 'inherent-trade-offs-fair-determination',
    where: t('Inherent Trade-Offs, Theorem 1.1', '《固有权衡》定理 1.1'),
    lesson: t(
      'That theorem concerns calibration and two balances of average scores. Here we compare conditional rates after a decision. A probability score and the thresholded decision encode different information.',
      '该定理讨论校准和两项平均分平衡。这里比较做出决定后的条件比率。概率分数和阈值化的决定保留的信息不同。',
    ),
  },
  checks: [
    [
      t('Does a single threshold force equal opportunity?', '统一阈值能保证机会均等吗？'),
      t(
        'No. Among positive cases the score distributions can differ, so the same cutoff can select different fractions.',
        '不能。正例内部的分数分布可能不同，同一条线可以选出不同比例。',
      ),
    ],
    [
      t(
        'When would equalized odds also yield equal selection rates?',
        '均等化赔率何时也给出相同的总入选率？',
      ),
      t(
        'With shared rates the gap factors into the difference in positive fractions times t − f. Equal positive fractions or equal t and f makes it vanish.',
        '条件率相同时，总体差距可分解为正例比例差乘以 t − f。正例比例相同，或 t 与 f 相等，差距就消失。',
      ),
    ],
  ],
  locations: t(
    'Definitions 2.1 and 2.2, Section 4 on post-processing and Section 7, especially pp. 17–18 and Figure 11.',
    '定义 2.1 和 2.2、第 4 节后处理和第 7 节，特别是第 17–18 页与图 11。',
  ),
  model: trace(
    'proof',
    t('What happens when the denominator changes?', '分母变化后会怎样？'),
    t('Positive cases', '正例数'),
    t(
      'Use 100 hypothetical applicants. Select 80% of positives and 20% of negatives. Move the number of positives and sum the two selected groups. Counts are expected values.',
      '设有 100 位虚构申请者。正例选 80%，负例选 20%。改变正例数，再把两类入选数相加。计数均为期望值。',
    ),
    9,
    [5.0, 10.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0, 70.0, 75.0, 80.0, 90.0, 95.0],
    {
      label: t('Selected positives', '入选正例'),
      tex: String.raw`0.8\cdot @x`,
      compute: (x) => 0.8 * x,
    },
    {
      label: t('Selected negatives', '入选负例'),
      tex: String.raw`0.2(100-@x)`,
      compute: (x, _a) => 0.2 * (100 - x),
    },
    {
      label: t('Selection rate (%)', '总入选率（%）'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
