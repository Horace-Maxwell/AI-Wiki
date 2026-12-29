import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'theory-learnable',
  edition: 'Communications of the ACM 1984',
  question: t(
    'How much evidence is enough to stop worrying about unseen cases?',
    '看过多少例子，才能对未见情况有把握？',
  ),
  baseline: t(
    'A jar contains colored marbles in unknown proportions. Seeing every color may take arbitrarily long if one is very rare. A different goal is to cover almost all probability mass with high confidence. Valiant uses this distinction to make learning a mathematical question.',
    '罐中有各种颜色的弹珠，比例未知。若有一种极罕见，想集齐所有颜色可能要等很久。另一个目标是以高置信度覆盖几乎全部概率质量。Valiant 利用这种区别将学习变成数学问题。',
  ),
  mechanism: t(
    'Distinguish error tolerance ε on future draws from failure probability δ over training samples. Here is a related finite-class argument in modern notation. Assume independent labeled examples, a correct rule in a fixed finite class H and a learner returning a consistent rule. Any particular rule with error above ε survives m draws with probability at most (1 − ε) to the m. Sum over candidate rules.',
    '分清未来抽样的误差容忍度 ε 与训练样本导致失败的概率 δ。下面用现代记号给出相关的有限类论证。假设带标签样本独立同分布，固定有限类 H 中有正确规则，学习器返回与训练集一致的规则。任一错误率超过 ε 的规则通过 m 次检查的概率至多是 (1 − ε) 的 m 次方。再对候选规则求和。',
  ),
  formula: String.raw`\begin{aligned}P(\exists\text{ bad consistent }h)&\le |H|(1-\epsilon)^m\le |H|e^{-m\epsilon}\\m&\ge\frac{\log|H|+\log(1/\delta)}{\epsilon}\end{aligned}`,
  walk: t(
    'Take 100 rules, tolerated error 0.05 and failure probability 0.01. The sufficient bound is log(10,000)/0.05, rounded up to 185 observations. It is a conservative guarantee under these assumptions. A particular problem may need fewer examples.',
    '取 100 条规则、容忍误差 0.05、失败概率 0.01。充分条件是 log(10,000)/0.05，向上取整得到 185 个观测。这是在上述假设下的保守保证。具体问题可能需要更少。',
  ),
  experiment: t(
    'Section 4 gives a sampling argument for a jar with a bounded number of types. The target can be 99% mass with confidence above 99%. Section 5 studies conjunctions of clauses of bounded width k. For fixed k, a polynomial-size list of possible clauses can be narrowed by discarding clauses contradicted by positive examples.',
    '第 4 节对种类数有界的弹珠罐给出抽样论证。目标可取以超过 99% 的置信度覆盖 99% 的质量。第 5 节研究宽度受 k 限制的子句之合取。固定 k 时，可能的子句列表规模为多项式，可以丢掉与正例矛盾的子句来缩小列表。',
  ),
  comparison: {
    kind: 'example',
    title: t('How costly is a stricter error tolerance?', '误差要求更严格要多看多少样本？'),
    metric: t('Sufficient sample count', '充分样本数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('ε = 0.2', 'ε = 0.2'), 47.0],
      [t('ε = 0.1', 'ε = 0.1'), 93.0],
      [t('ε = 0.05', 'ε = 0.05'), 185.0],
      [t('ε = 0.02', 'ε = 0.02'), 461.0],
      [t('ε = 0.01', 'ε = 0.01'), 922.0],
    ],
    pair: [0, 4],
    at: t(
      'Finite-class illustration with 100 rules, δ = 0.01 and natural log. Counts rounded up.',
      '有限类示例，100 条规则，δ = 0.01，取自然对数并向上取整。',
    ),
  },
  interpretation: t(
    'Halving ε roughly doubles the sufficient count. Tightening δ enters through a logarithm. This plot illustrates the modern bound, separate from the paper’s particular sampling function and access protocol.',
    '将 ε 减半，充分样本数约翻倍。收紧 δ 则通过对数起作用。图示采用现代界，论文的具体抽样函数和访问协议另有设定。',
  ),
  caveat: t(
    'A sample guarantee alone does not yield a fast way to find a consistent rule. The original framework also considers allowed queries, representation size and polynomial running time. Noisy labels can break the consistency assumption.',
    '样本保证本身没有给出快速寻找一致规则的方法。原框架还考虑可用查询、表示大小与多项式运行时间。标签噪声可能破坏一致性假设。',
  ),
  next: {
    title: 'Induction of Decision Trees',
    url: 'https://hunch.net/~coms-4771/quinlan.pdf',
    guide: 'induction-decision-trees',
    where: t(
      'Induction of Decision Trees, Section 4 and the chess example',
      '决策树归纳，第 4 节与棋局例子',
    ),
    lesson: t(
      'ID3 makes local choices to construct a tree. Ask separately how large the possible tree class is and what guarantee a particular greedy search actually satisfies.',
      'ID3 通过局部选择构造树。应分别问可能的树类有多大，以及特定贪心搜索实际满足什么保证。',
    ),
  },
  checks: [
    [
      t(
        'Does δ = 0.01 mean the classifier mislabels 1% of new examples?',
        'δ = 0.01 是分类器会分错 1% 新例子吗？',
      ),
      t(
        'It bounds the probability that training yields a rule exceeding the specified error tolerance. That tolerance is ε.',
        '它限制训练产生错误率超过指定容忍度的规则的概率。容忍度由 ε 给出。',
      ),
    ],
    [
      t('Why is fixed k important in the clause example?', '子句例子为什么强调 k 固定？'),
      t(
        'The list grows on the order of a power of the number of variables, with exponent depending on k. Allowing k to grow removes the fixed polynomial degree.',
        '列表规模按变量数的幂增长，指数依赖 k。若 k 也增长，就失去了固定的多项式次数。',
      ),
    ],
  ],
  locations: t(
    'Sections 1, 4 and 5, including the sampling lemma and the k-CNF construction.',
    '第 1、4、5 节，含抽样引理与 k-CNF 构造。',
  ),
  model: trace(
    'proof',
    t('How much does expanding the rule list cost?', '扩大规则表要多付多少样本？'),
    t('Candidate rules', '候选规则数'),
    t(
      'Keep ε at 0.05 and δ at 0.01. Apply the finite-class bound to a fixed set of candidate rules. Round the result upward.',
      '固定 ε 为 0.05、δ 为 0.01。对固定候选规则集使用有限类界。结果向上取整。',
    ),
    6,
    [1.0, 2.0, 5.0, 10.0, 20.0, 50.0, 100.0, 200.0, 500.0, 1000.0, 10000.0],
    {
      label: t('Log term', '对数项'),
      tex: String.raw`\ln(@x/0.01)`,
      compute: (x) => Math.log(x / 0.01),
    },
    { label: t('Raw bound', '未取整下界'), tex: String.raw`@a/0.05`, compute: (_x, a) => a / 0.05 },
    {
      label: t('Sufficient count', '充分样本数'),
      tex: String.raw`\lceil @b\rceil`,
      compute: (_x, _a, b) => Math.ceil(b),
    },
  ),
} satisfies Review;
