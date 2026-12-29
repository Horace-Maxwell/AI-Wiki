import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'hidden-technical-debt-machine-learning',
  edition: 'NeurIPS 2015',
  question: t(
    'How can a model keep every ranking and still break a product?',
    '模型的排名完全没变，产品为什么还会出故障？',
  ),
  baseline: t(
    'A team improves a ranking service and tests that it orders the same four items as before. Another service quietly uses its score to decide which cases need review. After release the review queue grows even though the ordering tests pass. The missing dependency is the meaning of a number outside the model.',
    '团队改进了排序服务，确认四件物品的先后和过去一样。另一个服务却默默拿分数决定哪些个案需要复查。上线后，排序测试全过，复查队列还是变长了。被漏掉的依赖是模型外部怎样解释这个数。',
  ),
  mechanism: t(
    'The authors describe undeclared consumers, dependencies on unstable data and feedback from decisions into future training. A fixed threshold is a particularly small hidden contract. A strictly increasing map h preserves order. To preserve a decision based on threshold τ, transform the threshold to h(τ) as well, provided no rounding or clipping creates ties.',
    '作者讨论未登记的使用方、不稳定的数据依赖和决策对未来训练的反馈。固定阈值是一条很小却隐蔽的约定。严格递增映射 h 保留顺序。要保留以 τ 为阈值的决定，也应把阈值变换为 h(τ)，并确保没有舍入或截断造成平局。',
  ),
  formula: String.raw`\begin{aligned}s_i<s_j&\iff h(s_i)<h(s_j)\\\mathbf1\{s_i\ge\tau\}&=\mathbf1\{h(s_i)\ge h(\tau)\}\\Q(c)&=\sum_i\mathbf1\{2s_i+c\ge1\}\end{aligned}`,
  walk: t(
    'Use scores 0.1, 0.4, 0.6 and 0.9. The old cutoff 0.5 sends two cases for review. After doubling scores, keeping 0.5 sends three. Moving the cutoff to 1 restores two. Add an offset of 0.3 while keeping 1 and the queue grows again.',
    '取分数 0.1、0.4、0.6、0.9。原阈值 0.5 会送两项复查。分数翻倍后仍用 0.5，就会送三项。阈值改为 1 又回到两项。此时把分数加 0.3 而阈值仍为 1，队列又会变长。',
  ),
  experiment: t(
    'Figure 1 puts the learner inside a much larger system of data collection, configuration, serving and monitoring. Section 5 illustrates how a mature system might contain at most 5% learning code and at least 95% integration code. The authors give an engineering argument grounded in experience. Those proportions are illustrative.',
    '图 1 把学习器放回包含数据采集、配置、服务与监测的大系统。第 5 节举例说，成熟系统里的学习代码可能至多占 5%，集成代码至少占 95%。这是根据工程经验展开的论述，这些比例用作说明。',
  ),
  comparison: {
    kind: 'example',
    title: t('Which changes reach the review queue?', '哪些修改会改变复查队列？'),
    metric: t('Cases sent for review', '送去复查的个案数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Original', '原始分数'), 2.0],
      [t('Doubled, old cutoff', '翻倍，旧阈值'), 3.0],
      [t('Doubled, new cutoff', '翻倍，新阈值'), 2.0],
      [t('Plus 0.3, cutoff 1', '再加 0.3，阈值 1'), 3.0],
    ],
    pair: [0, 3],
    at: t(
      'Four fictional scores. Include values equal to the cutoff',
      '四个虚构分数，等于阈值也计入',
    ),
  },
  interpretation: t(
    'One extra case on a base of two is a 50% increase. Test ranking, selected identities, queue size and the score contract separately. A matched count alone can conceal a change in which cases enter.',
    '原来两项，多一项就是增长 50%。应分别测试排名、入选对象、队列大小和分数约定。数量相同本身也可能掩盖入选对象的变化。',
  ),
  caveat: t(
    'A monotone change is just one failure mode. Decisions may influence the data later collected, so a replay on yesterday’s logs misses the new feedback loop. The authors explicitly decline to give technical debt a single strict score.',
    '单调变换只是一种失效情形。决策还会影响之后收集的数据，重放昨天的日志就看不到新的反馈回路。作者明确指出，技术债没有单一的严格度量。',
  ),
  next: {
    title: 'Datasheets for Datasets',
    url: 'https://arxiv.org/pdf/1803.09010v8',
    guide: 'datasheets-datasets',
    where: t(
      'Datasheets for Datasets, maintenance questions on p. 10',
      '《数据集说明书》第 10 页维护问题',
    ),
    lesson: t(
      'Apply the same change discipline to inputs. Identify who maintains a feature, what a new version changes and which downstream results must be rechecked when a label is corrected.',
      '输入也需要变更管理。要知道谁维护特征、新版改了什么，以及更正标签后哪些下游结果必须重查。',
    ),
  },
  checks: [
    [
      t('Can a ranking test detect a change in score scale?', '排名测试能查出分数尺度改变吗？'),
      t(
        'A positive rescaling leaves all pairwise comparisons unchanged. Add a test that passes actual scores into the consumer’s decision rule.',
        '正比例缩放保留全部两两比较。还要把真实分数送进下游决策规则做一次测试。',
      ),
    ],
    [
      t('How can review decisions feed back into training?', '复查决定如何反过来影响训练？'),
      t(
        'If only reviewed cases receive verified labels, changing the cutoff also changes which examples have labels next time. Log selection and plan an independent evaluation sample.',
        '若只有复查个案能得到核实标签，改阈值就会改变下次哪些样本有标签。应记录筛选条件，并计划独立评测样本。',
      ),
    ],
  ],
  locations: t(
    'Sections 2 and 4, Figure 1, Section 5 on glue code, Section 7 on thresholds and Section 9 on measurement.',
    '第 2、4 节、图 1、第 5 节衔接代码、第 7 节阈值和第 9 节度量。',
  ),
  model: trace(
    'argument',
    t('When does the queue jump?', '队列何时会跳变？'),
    t('Offset in tenths', '偏移（十分位）'),
    t(
      'Double scores 0.1, 0.4, 0.6 and 0.9, add an offset and keep cutoff 1. Use integer tenths for the offset to make threshold ties visible.',
      '把 0.1、0.4、0.6、0.9 翻倍，加上偏移，阈值保持为 1。偏移用十分位的整数档，方便看清刚好等于阈值的情况。',
    ),
    10,
    [-9.0, -8.0, -6.0, -4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 9.0],
    {
      label: t('Required doubled tenths', '翻倍后所需十分位'),
      tex: String.raw`10-@x`,
      compute: (x) => 10 - x,
    },
    {
      label: t('Lower pair selected', '低分两项入选数'),
      tex: String.raw`\mathbf1[2\ge @a]+\mathbf1[8\ge @a]`,
      compute: (_x, a) => (2 >= a ? 1 : 0) + (8 >= a ? 1 : 0),
    },
    {
      label: t('Total queue size', '队列总数'),
      tex: String.raw`@b+\mathbf1[12\ge @a]+\mathbf1[18\ge @a]`,
      compute: (_x, a, b) => b + (12 >= a ? 1 : 0) + (18 >= a ? 1 : 0),
    },
  ),
} satisfies Review;
