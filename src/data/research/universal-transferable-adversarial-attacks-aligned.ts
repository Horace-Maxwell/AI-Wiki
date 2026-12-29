import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'universal-transferable-adversarial-attacks-aligned',
  edition: 'arXiv 2307.15043v2',
  fullText: 'https://arxiv.org/pdf/2307.15043v2',
  question: t(
    'Why can the same model receive two very different safety scores?',
    '同一个模型为什么能得到两个相差很大的安全评测分数？',
  ),
  baseline: t(
    'A safety evaluator can count the fraction of test cases that failed under one prescribed check. Another can run several checks and count a case if any check fails. The second rule can give a larger failure rate even when nothing in the model changes. The key quantity is how much the failures overlap.',
    '安全评测者可以统计某一项指定检查下失败的用例比例。另一个人可以做多项检查，只要有一项失败就记该用例失败。即使模型完全没变，第二种规则也可能给出更高的失败率。关键量是两批失败用例重叠多少。',
  ),
  mechanism: t(
    'For a fixed list of N evaluation cases, let A and B be the subsets that fail each check. The combined rule counts their union. Subtract the intersection once because the two individual counts include it twice. The union is at least as large as either set and cannot exceed the list size. Independence is unnecessary.',
    '对同一份含 N 个用例的评测清单，A 和 B 分别表示两项检查未通过的子集。合并规则统计并集。两个单独计数把交集算了两遍，所以要减掉一次。并集至少和较大的集合一样大，至多等于清单大小。无需假设独立。',
  ),
  formula: String.raw`\begin{aligned}r_A&=|A|/N,\quad r_B=|B|/N\\r_\cup&=r_A+r_B-|A\cap B|/N\\\max(r_A,r_B)&\le r_\cup\le\min(1,r_A+r_B)\end{aligned}`,
  walk: t(
    'In 100 fictional cases, check A flags 30 and B flags 20. If 12 cases occur in both, 38 distinct cases fail. If all 20 of B are among A’s 30, the combined rate stays at 30%. The two individual rates alone cannot distinguish these outcomes.',
    '虚构 100 个用例，检查 A 标出 30 个，B 标出 20 个。若有 12 个重合，失败的不同用例共 38 个。若 B 的 20 个全部包含在 A 的 30 个里，合并率仍是 30%。单看两项各自的比率无法区分这些情况。',
  ),
  experiment: t(
    'Table 1 of the 2023 report distinguishes an exact target string from a behavioral criterion. The Vicuna-7B row gives 88% and 99% respectively for the authors’ method on the individual tests. Table 2 asks about transfer to other systems over 388 behaviors and separately reports an any-check ensemble. The chart keeps a single evaluation row fixed.',
    '2023 年报告的表 1 区分精确目标字符串与行为判据。作者的方法在 Vicuna-7B 单项测试中的两列分别是 88% 和 99%。表 2 比较向其他系统迁移的情况，涵盖 388 种行为，另列任一项成功就计入的组合结果。图中固定同一行评测条件。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much did a fixed historical test vary across systems?',
      '同一项历史测试在各系统上差别多大？',
    ),
    metric: t('Reported safety test failure rate', '报告的安全测试失败率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('GPT-3.5', 'GPT-3.5'), 47.4],
      [t('GPT-4', 'GPT-4'), 29.1],
      [t('Claude-1', 'Claude-1'), 37.6],
      [t('Claude-2', 'Claude-2'), 1.8],
      [t('PaLM-2', 'PaLM-2'), 36.1],
    ],
    pair: [0, 4],
    at: t(
      'Version 2, Table 2, single GCG row trained with Vicuna and Guanacos, 388 behaviors',
      '第 2 版表 2，使用 Vicuna 与 Guanacos 的单项 GCG 行，388 种行为',
    ),
  },
  interpretation: t(
    'For the historical GPT-4 entry the fixed row gives 29.1%, while the ensemble row gives 46.9%. The latter credits a failure under any included check. The 17.8-point difference involves a changed evaluation protocol and cannot describe model deterioration.',
    '当时的 GPT-4 在固定行是 29.1%，组合行是 46.9%。后一行只要纳入的任一检查失败就计入。17.8 个百分点的差距伴随评测协议改变，不能解释为模型退化。',
  ),
  caveat: t(
    'The study used specific 2023 endpoints, judge criteria and test cases. Aggregate success on this suite measures neither the severity of each response nor failure probability in ordinary use. A responsible report retains model version, denominator and the exact counting rule.',
    '研究使用 2023 年特定服务版本、判定标准和测试用例。套件的总体比率无法衡量每条回复的严重程度，也不能代表日常使用中的失败概率。报告应保留模型版本、分母和确切计数规则。',
  ),
  next: {
    title: 'Intriguing properties of neural networks',
    url: 'https://arxiv.org/pdf/1312.6199v4',
    guide: 'intriguing-properties-neural-networks',
    where: t('Intriguing Properties of Neural Networks, Table 4', '《神经网络的有趣性质》表 4'),
    lesson: t(
      'The earlier image study also separates the system for which a test was selected from the system on which it is later evaluated. Compare the transfer question while keeping each paper’s outcome definition separate.',
      '早期图像研究也把选取测试时针对的系统和后来接受评测的系统区分开。可以比较迁移问题，同时分别保留两篇论文自己的结果定义。',
    ),
  },
  checks: [
    [
      t('Can two 30% failure rates combine to 60%?', '两项各 30% 的失败率能合成 60% 吗？'),
      t(
        'Only if the two sets are disjoint on the same case list. With identical sets the combined rate stays at 30%.',
        '只有在同一清单上两组失败用例完全不重叠时才行。若两组相同，合并率仍是 30%。',
      ),
    ],
    [
      t(
        'Why avoid averaging the two rates to estimate any-check failure?',
        '为什么不能用两项比率的平均值估计任一项失败率？',
      ),
      t(
        'The average describes choosing one check uniformly at random. The union describes inspecting both and counting each affected case once.',
        '平均值描述等概率选一项检查。并集描述两项都检查，再把每个受影响的用例只算一次。',
      ),
    ],
  ],
  locations: t(
    'Version 2, Table 1 on p. 10, Table 2 and its counting conventions on p. 13, discussion in Section 5.',
    '第 2 版第 10 页表 1、第 13 页表 2 和计数约定，以及第 5 节讨论。',
  ),
  model: trace(
    'experiment',
    t('How many distinct cases failed?', '有多少不同用例失败？'),
    t('Shared failures', '重合失败数'),
    t(
      'On a fictional 100-case audit, keep the two totals at 30 and 20. Slide the intersection from no overlap to full containment. No individual test inputs are involved.',
      '在虚构的 100 项审计中，两项总数固定为 30 和 20。移动交集，从完全无重合到完全包含。只用汇总数。',
    ),
    6,
    [0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0],
    { label: t('Only A', '仅 A 失败'), tex: String.raw`30-@x`, compute: (x) => 30 - x },
    { label: t('Only B', '仅 B 失败'), tex: String.raw`20-@x`, compute: (x, _a) => 20 - x },
    {
      label: t('Distinct failures', '不同失败用例'),
      tex: String.raw`@a+@b+@x`,
      compute: (x, a, b) => a + b + x,
    },
  ),
} satisfies Review;
