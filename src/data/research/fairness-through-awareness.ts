import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'fairness-through-awareness',
  edition: 'ITCS 2012 · arXiv 1104.3913v2',
  fullText: 'https://arxiv.org/pdf/1104.3913v2',
  question: t(
    'Can two people receive different outcomes under a rule that treats them identically?',
    '按相同规则对待两个人，结果还能不一样吗？',
  ),
  baseline: t(
    'Suppose two equally qualified applicants enter a lottery for a single place. They cannot both win. A useful comparison asks whether they had equal chances before the draw. Dwork and colleagues generalize that comparison to pairs of people who are close, though not identical, for the task.',
    '两名条件相同的申请者抽签争一个名额，两个人不可能同时中签。一个有用的比较是抽签之前机会是否相等。德沃克等人把比较推广到那些就当前任务而言相近、却并不相同的人。',
  ),
  mechanism: t(
    'A randomized rule M maps each person to a probability distribution over outcomes. A task-specific distance d limits how far those distributions may differ. With total variation, add the absolute probability gaps and divide by two. For a binary outcome the two gaps are equal, so the distance reduces to the difference in selection probabilities in absolute value.',
    '随机规则 M 为每个人给出一个结果分布。任务相关距离 d 限制两个分布能差多远。使用总变差时，把各结果的概率差绝对值相加再除以二。二元结果的两项差距一样大，所以距离简化为入选概率差的绝对值。',
  ),
  formula: String.raw`\begin{aligned}D_{\rm TV}(P,Q)&=\tfrac12\sum_a|P(a)-Q(a)|\\D_{\rm TV}(M(x),M(y))&\le d(x,y)\\|p_x-p_y|&\le d(x,y)\quad\text{(binary)}\end{aligned}`,
  walk: t(
    'If one probability is 0.6 and the allowed distance is 0.1, the other can lie anywhere from 0.5 to 0.7. A proposal of 0.8 exceeds the allowed gap by 0.1. Distance zero would force identical chances, though the realized decisions can still differ.',
    '一个人的概率为 0.6，允许距离为 0.1，另一个人的概率可以在 0.5 至 0.7 之间。若提议给 0.8，差距就超出 0.1。距离为零时两人机会必须相同，实际结果仍可能不同。',
  ),
  experiment: t(
    'For finite sets and linear expected loss, the absolute differences can be bounded using auxiliary variables in a linear program. To compare groups, couple members from their two distributions and average the pairwise bounds. The cheapest coupling gives the earthmover distance. Theorem 3.3 shows it bounds the maximum statistical disparity and equals that maximum for a metric bounded by 1.',
    '对有限集合与线性期望损失，可以在线性规划里引入辅助变量约束绝对差。比较群体时，给两组分布构造配对，平均各对的界。代价最低的配对给出推土机距离。定理 3.3 证明它是最大统计差距的上界，且当度量不超过 1 时等于这个最大值。',
  ),
  comparison: {
    kind: 'example',
    title: t('Which proposals exceed a distance of 0.1?', '哪些提议超过距离 0.1？'),
    metric: t('Excess above the allowed probability gap', '超出许可范围的概率差'),
    unit: '',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('p = 0.3', 'p = 0.3'), 0.2],
      [t('p = 0.5', 'p = 0.5'), 0.0],
      [t('p = 0.6', 'p = 0.6'), 0.0],
      [t('p = 0.7', 'p = 0.7'), 0.0],
      [t('p = 0.8', 'p = 0.8'), 0.1],
    ],
    pair: [0, 4],
    at: t(
      'Binary toy rule with reference probability 0.6 and distance 0.1',
      '二元示例，参照概率 0.6，距离 0.1',
    ),
  },
  interpretation: t(
    'Three proposals have zero excess. The constraint permits all three. A separate loss or policy objective is needed to choose among them. Picking the midpoint by default would introduce another assumption.',
    '三个提议的超额都为零，约束允许这三种选择。要决定选哪一个，还需要另设损失或政策目标。默认取中点也额外加了一项假设。',
  ),
  caveat: t(
    'The metric encodes judgments about relevant similarity. A biased choice can pass every numerical check. The theorem concerns the worst disparity over admissible rules, so one particular rule can have a much smaller gap.',
    '度量包含对何种相似性有意义的判断。带偏见的度量也能通过全部数值检查。定理讨论允许规则中的最大差距，具体一条规则的差距可能小得多。',
  ),
  next: {
    title: 'Equality of Opportunity in Supervised Learning',
    url: 'https://arxiv.org/pdf/1610.02413v1',
    guide: 'equality-opportunity-supervised-learning',
    where: t('Equality of Opportunity, Section 2', '《机会均等》第 2 节'),
    lesson: t(
      'Pairwise constraints limit differences between individuals. Equalized odds compares groups after conditioning on the observed outcome. Equal group rates can hide a large difference between two similar people.',
      '成对约束限制个人之间的差异。均等化赔率则在给定已观测结果后比较群体。群体比率相等仍可能掩盖两个相似个体之间的巨大差别。',
    ),
  },
  checks: [
    [
      t('Why does total variation include the factor one half?', '总变差里为什么有二分之一？'),
      t(
        'Moving 0.1 probability mass out of one outcome and into another changes two coordinates by 0.1 each. Halving counts the moved mass once.',
        '从一个结果移出 0.1 的概率再放到另一个结果，两个坐标都会改变 0.1。除以二让搬动的概率只算一次。',
      ),
    ],
    [
      t(
        'Does assigning everybody the same lottery satisfy the constraint?',
        '给所有人同一种彩票是否符合约束？',
      ),
      t(
        'Yes, every pair has distance zero between outputs. That proves feasibility and says nothing about whether the allocation serves its purpose.',
        '符合，每对输出之间的距离都为零。这说明约束有可行解，至于是否达成分配目的还要另行判断。',
      ),
    ],
  ],
  locations: t(
    'Definition 2.1, Lemma 2.1 and Section 3.2, especially Theorem 3.3.',
    '定义 2.1、引理 2.1 和第 3.2 节，尤其是定理 3.3。',
  ),
  model: trace(
    'proof',
    t('Where does the permissible band end?', '允许的区间到哪里结束？'),
    t('Second probability', '第二个概率'),
    t(
      'Fix the first probability at 0.6. Vary the second. Watch how a tolerance of 0.1 cuts a flat region into the excess curve. The input is a proposed probability, not an observed decision.',
      '固定第一人的概率为 0.6，改变第二人的概率。看看 0.1 的容差怎样让超额曲线出现平坦区。输入是拟定概率，并非观察到的决定。',
    ),
    8,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Selection gap', '入选概率差'),
      tex: String.raw`\lvert @x-0.6\rvert`,
      compute: (x) => Math.abs(x - 0.6),
    },
    {
      label: t('Rejection gap', '未选概率差'),
      tex: String.raw`\lvert(1-@x)-0.4\rvert`,
      compute: (x, _a) => Math.abs(1 - x - 0.4),
    },
    {
      label: t('Excess distance', '超额距离'),
      tex: String.raw`\max(0,\tfrac{@a+@b}{2}-0.1)`,
      compute: (_x, a, b) => Math.max(0, (a + b) / 2 - 0.1),
    },
  ),
} satisfies Review;
