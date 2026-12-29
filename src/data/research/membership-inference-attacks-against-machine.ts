import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'membership-inference-attacks-against-machine',
  edition: 'IEEE S&P 2017 · arXiv 1610.05820v2',
  fullText: 'https://arxiv.org/pdf/1610.05820v2',
  question: t(
    'Can two systems score the same on their task yet reveal different amounts about training membership?',
    '两个系统任务分数相同，透露的训练成员信息能相差多少？',
  ),
  baseline: t(
    'An auditor may ask whether a system’s outputs differ systematically for examples used in training and examples held out. The model’s ordinary accuracy counts correct task labels. A membership audit asks a second binary question about inclusion in the training set. Confusing those two accuracies changes the meaning of a result.',
    '审计者可能想知道，系统对训练样本与留出样本的输出是否有系统差别。模型的日常准确率统计任务标签答对多少。成员审计另问一个二元问题，即样本是否曾进入训练集。混淆两种准确率就改变了结果的含义。',
  ),
  mechanism: t(
    'In an authorized evaluation with known membership, let TP and TN count correct member and nonmember judgments. FP counts false member flags, FN missed members. Accuracy uses all N records, precision uses flagged records and recall uses real members. In a balanced audit a plain coin flip has expected accuracy one half. A higher measured accuracy signals distinguishability under that test.',
    '在成员身份已知的授权评测中，TP、TN 分别是正确判断的成员数与非成员数，FP 是误报成员数，FN 是漏报成员数。准确率以全部 N 条为分母，精确率只看被标记项，召回率只看真实成员。平衡审计中掷公平硬币的期望准确率为一半。更高的实测准确率说明在这项测试下两类可以区分。',
  ),
  formula: String.raw`\begin{aligned}N&=TP+TN+FP+FN\\\mathrm{accuracy}&=(TP+TN)/N\\\mathrm{precision}&=TP/(TP+FP),\quad\mathrm{recall}=TP/(TP+FN)\end{aligned}`,
  walk: t(
    'In 100 fictional members and 100 nonmembers, suppose 80 members are correctly flagged and 20 nonmembers wrongly flagged. Then 80 nonmembers are correctly cleared. Accuracy, precision and recall all happen to be 80%. Changing only the false flags breaks this coincidence.',
    '虚构的成员和非成员各 100 人。若 80 名成员被正确标记，20 名非成员被误报，就还有 80 名非成员被正确排除。准确率、精确率和召回率碰巧都是 80%。只改误报数就能打破这个巧合。',
  ),
  experiment: t(
    'Table III compares mitigations on the authors’ 100-class models. On Purchase, ordinary test accuracy is 0.66 both before filtering and with labels alone. Membership accuracy falls from 0.92 to 0.66. For the Texas model, label-only membership accuracy is 0.73, while ordinary test accuracy is 0.55.',
    '表 III 在作者的 100 类模型上比较缓解措施。Purchase 的普通测试准确率在过滤前和只给标签时都是 0.66，成员判断准确率从 0.92 降到 0.66。Texas 模型只给标签时，成员判断准确率为 0.73，普通测试准确率为 0.55。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much membership signal remained under each policy?',
      '各策略下还剩多少可辨别的成员信号？',
    ),
    metric: t('Membership audit accuracy on Purchase', 'Purchase 成员审计准确率'),
    unit: '%',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('Unfiltered', '未过滤'), 92.0],
      [t('Top score only', '只给最高分及类别'), 89.0],
      [t('Label only', '只给标签'), 66.0],
      [t('L2 λ = 0.001', 'L2 λ = 0.001'), 77.0],
      [t('L2 λ = 0.01', 'L2 λ = 0.01'), 53.0],
    ],
    pair: [0, 4],
    at: t(
      'Table III, Purchase, attack total accuracy converted from fractions',
      '表 III，Purchase，将成员判断总准确率从小数转为百分数',
    ),
  },
  interpretation: t(
    'The last setting approaches the balanced guessing reference but ordinary test accuracy drops to 63%. At λ = 0.001 ordinary accuracy is 72%. These are separate training choices, so compare utility alongside the audit result.',
    '末项接近平衡猜测参照值，但普通测试准确率降到 63%。λ = 0.001 时普通准确率为 72%。训练选择不同，审计结果要和用途表现一起看。',
  ),
  caveat: t(
    'A near-chance result in one audit is weak evidence for the absence of all leakage. A high aggregate score cannot establish the membership of any particular person. The paper reports historical configurations, and its numbers should stay tied to those experiments.',
    '一项审计接近随机，只能给出有限的未发现泄漏证据。汇总分数高也无法证明某个具体的人属于训练集。论文描述的是当时配置，数值应与那些实验绑定。',
  ),
  next: {
    title: 'Deep Learning with Differential Privacy',
    url: 'https://arxiv.org/pdf/1607.00133v2',
    guide: 'deep-learning-differential-privacy',
    where: t(
      'Deep Learning with Differential Privacy, Section 3.1',
      '《具有差分隐私的深度学习》第 3.1 节',
    ),
    lesson: t(
      'An audit measures one observed distinction. A differential privacy statement places a bound on output probabilities for neighboring datasets under a specified mechanism. Each answers a different assurance question.',
      '审计衡量一种实测差别。差分隐私陈述在指定机制下给相邻数据集的输出概率关系设界。两者回答的保障问题不同。',
    ),
  },
  checks: [
    [
      t('Can recall stay fixed while precision falls?', '召回率不变，精确率能下降吗？'),
      t(
        'Yes. Keep all true member flags and add false ones. The number of real members stays fixed, but true flags make up a smaller fraction of the flags.',
        '能。保留全部真标记，再加入误报。真实成员数不变，真标记在所有标记中的份额却变小。',
      ),
    ],
    [
      t(
        'Why can guessing accuracy exceed 50% in another audit?',
        '另一场审计中，猜测准确率为什么可能超过 50%？',
      ),
      t(
        'If 90% of cases are nonmembers, always guessing nonmember already scores 90%. Report class balance and conditional errors.',
        '如果 90% 的个案是非成员，一律猜非成员就能得 90%。需要交代类别比例和条件错误率。',
      ),
    ],
  ],
  locations: t(
    'Metric definitions on p. 3 and Table III with the mitigation discussion on p. 13.',
    '第 3 页指标定义、第 13 页表 III 及缓解措施讨论。',
  ),
  model: trace(
    'experiment',
    t('What changes when false alarms increase?', '误报变多时什么会改变？'),
    t('False member flags', '误报成员数'),
    t(
      'Keep 80 true member flags among 100 members. Among 100 nonmembers change the count falsely flagged. Follow total judgments, then compare accuracy with the unchanged 80% recall.',
      '100 名成员中固定正确标记 80 名。改变 100 名非成员中的误报数。跟着总判断数计算，再把准确率和固定的 80% 召回率相比。',
    ),
    3,
    [0.0, 5.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0],
    {
      label: t('Correct nonmembers', '正确排除人数'),
      tex: String.raw`100-@x`,
      compute: (x) => 100 - x,
    },
    {
      label: t('Correct judgments', '正确判断总数'),
      tex: String.raw`@a+80`,
      compute: (_x, a) => a + 80,
    },
    {
      label: t('Audit accuracy (%)', '审计准确率（%）'),
      tex: String.raw`\frac{100\cdot @b}{200}`,
      compute: (_x, _a, b) => (100 * b) / 200,
    },
  ),
} satisfies Review;
