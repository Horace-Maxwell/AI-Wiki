import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'highly-accurate-protein-structure-prediction',
  edition: 'Nature, 2021',
  fullText: 'https://papers.baulab.info/papers/also/Jumper-2021.pdf',
  question: t(
    'What does an error of less than an ångström actually measure?',
    '误差不到一埃，量的究竟是什么？',
  ),
  baseline: t(
    'Put two copies of a shape on different desks. Comparing their raw coordinates makes identical shapes look far apart. A fair geometric comparison first lines them up. The AlphaFold result also depends on which points count, where each shape is divided into domains and how results are summarized across targets.',
    '把同一形状的两个副本放到不同桌面上。直接比坐标，完全一样的形状也显得相隔很远。几何比较先要对齐。读懂 AlphaFold 的成绩，还得知道选哪些点、怎样划分结构域，以及如何汇总不同目标的结果。',
  ),
  mechanism: t(
    'The Evoformer exchanges information between a multiple sequence alignment and a table indexed by pairs of positions. A structure module gives the prediction explicit geometry. To read the evaluation, let d be a point’s distance after superposition. Square those distances over a retained set S, take their mean and then its square root. The domain comparison uses Cα positions at 95% residue coverage.',
    'Evoformer 让多序列比对表示和按位置对索引的表格交换信息。结构模块再给预测赋予明确的几何形状。看评测时，设 d 为叠合后一个点的距离。在保留点集 S 上把距离平方、求平均、再开方。结构域比较使用覆盖 95% 残基的 Cα 位置。',
  ),
  formula: String.raw`\begin{aligned}d_i&=\|R\hat p_i+t-p_i\|_2,\quad R\in SO(3)\\D(S)&=\sqrt{\frac{1}{|S|}\sum_{i\in S}d_i^2}\\D_{\rm typical}&=\operatorname{median}_{j}\,D(S_j)\end{aligned}`,
  walk: t(
    'Imagine four already aligned points with errors 1, 1, 1 and 3. Their mean distance is 1.5. The root mean square is √3, about 1.73, because the largest miss contributes 9 of the 12 squared units. This example retains every point.',
    '假设四个已经对齐的点误差为 1、1、1、3。平均距离是 1.5。均方根为 √3，约 1.73，因为总共 12 个平方单位里有 9 个来自最大偏差。这个例子保留所有点。',
  ),
  experiment: t(
    'In the blind CASP14 comparison, the reported 95% confidence intervals for the two median domain errors were 0.85–1.16 Å for AlphaFold and 2.7–4.0 Å for the next method. Coverage describes which positions enter a score. Confidence intervals describe uncertainty around the summary. The two occurrences of 95% answer different questions.',
    '在 CASP14 盲评中，AlphaFold 结构域误差中位数的 95% 置信区间为 0.85–1.16 埃，次优方法为 2.7–4.0 埃。覆盖率说明哪些位置参与计分，置信区间说明汇总量的不确定性。两个 95% 回答不同问题。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How far apart were the median domain errors?', '结构域误差的中位数相差多少？'),
    metric: t('Median Cα RMSD at 95% coverage', '覆盖 95% 时 Cα 均方根偏差的中位数'),
    unit: ' Å',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Next best method', '次优方法'), 2.8],
      [t('AlphaFold', 'AlphaFold'), 0.96],
    ],
    pair: [0, 1],
    at: t(
      'Main text and Figure 1a, CASP14 domains, ångströms',
      '正文与图 1a，CASP14 结构域，单位为埃',
    ),
  },
  interpretation: t(
    'The medians differ by 1.84 Å. This difference need not equal the median of paired improvements. A separate evaluation on 3,144 filtered chains gives 1.46 Å. Whole chains can include relative positioning errors between domains.',
    '两项中位数相差 1.84 埃，未必等于各目标配对改进量的中位数。另一项评测在筛选后的 3,144 条链上得到 1.46 埃。整链误差还会计入结构域之间的相对位置偏差。',
  ),
  caveat: t(
    'A single distance statistic can conceal regions with much larger errors. The paper discusses reduced accuracy with sparse alignments and substantial contacts across chains. Predicted local confidence is a different quantity from a measured global deviation.',
    '单个距离统计量会掩盖误差较大的局部。论文讨论了比对稀疏以及跨链接触较多时精度下降的情形。模型预测的局部置信度和实测的整体偏差也不能混用。',
  ),
  next: {
    title: 'Neural Message Passing for Quantum Chemistry',
    url: 'https://proceedings.mlr.press/v70/gilmer17a/gilmer17a.pdf',
    guide: 'neural-message-passing-quantum-chemistry',
    where: t('Neural Message Passing, Section 2 on readout', '《神经消息传递》第 2 节的读出操作'),
    lesson: t(
      'A graph readout can compress many node states into one property. A geometric prediction must preserve which point belongs to which position. Compare what information each output can discard.',
      '图读出可以把很多节点状态压成一个属性。几何预测则要保留点和位置之间的对应。可以比较这两种输出各能舍弃什么信息。',
    ),
  },
  checks: [
    [
      t('Can a rigid rotation change the best aligned error?', '刚性旋转会改变最佳对齐误差吗？'),
      t(
        'With the same correspondences and a new optimal alignment, the rotation can be undone. A mirror reflection is outside the proper rotations in the formula.',
        '对应关系不变并重新求最佳对齐时，可以把旋转消掉。镜像反射不属于公式中的正旋转。',
      ),
    ],
    [
      t(
        'Does a median below 1 Å mean every point is within 1 Å?',
        '中位数小于 1 埃，是否每个点都在 1 埃以内？',
      ),
      t(
        'No. The median ranks domain scores, and each score already combines many distances. A small middle score can coexist with large errors in individual points and domains.',
        '不能这样推断。中位数对结构域分数排序，每个分数又汇总了很多距离。中间分数很小，个别点和结构域仍可能偏差很大。',
      ),
    ],
  ],
  locations: t(
    'Main text and Figures 1a and 2, Evoformer overview and the discussion of alignment depth and cross-chain contacts.',
    '正文及图 1a 与图 2、Evoformer 概述、比对深度和跨链接触讨论。',
  ),
  model: trace(
    'experiment',
    t('How much can one point move the RMS error?', '一个点能把均方根误差拉高多少？'),
    t('Fourth distance', '第四个距离'),
    t(
      'Use four abstract points after alignment. Keep three errors fixed at 1 and change the last distance. Include all four with equal weights.',
      '用四个已对齐的抽象点。前三个误差固定为 1，改变最后一个点的距离。四点全部保留，权重相同。',
    ),
    6,
    [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0],
    { label: t('Squared distance', '距离平方'), tex: String.raw`@x^2`, compute: (x) => x * x },
    {
      label: t('Mean square', '平方均值'),
      tex: String.raw`\frac{3+@a}{4}`,
      compute: (_x, a) => (3 + a) / 4,
    },
    {
      label: t('Root mean square', '均方根'),
      tex: String.raw`\sqrt{@b}`,
      compute: (_x, _a, b) => Math.sqrt(b),
    },
  ),
} satisfies Review;
