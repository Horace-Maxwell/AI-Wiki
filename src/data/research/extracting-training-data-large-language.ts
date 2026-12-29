import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'extracting-training-data-large-language',
  edition: 'USENIX Security 2021 · arXiv 2012.07805v2',
  fullText: 'https://arxiv.org/pdf/2012.07805v2',
  question: t(
    'Of 1,800 selected samples, 604 were distinct memorized examples. What fraction does that describe?',
    '1,800 个入选样本中找出 604 个不同的记忆样例。这个比率描述什么？',
  ),
  baseline: t(
    'A language model can reproduce a passage that appeared in training. A researcher can also find a common phrase in many documents by coincidence. This paper asks what evidence supports a claim of memorization, and the answer depends on how candidates were selected, checked and counted.',
    '语言模型可能重现训练中的段落，常见短语也可能碰巧出现在许多文档里。这篇论文追问什么证据能支持记忆现象的判断。答案取决于如何选择、核查和计数候选内容。',
  ),
  mechanism: t(
    'Distinguish the N review slots, the M slots containing confirmed material and the U distinct examples after combining repeats. In a simplified audit where each slot represents at most one example, U cannot exceed M. Divide U by N for distinct yield and M by N for the fraction of reviewed slots with a match. Neither uses all possible model outputs as the denominator.',
    '要分清 N 个审查名额、含确认材料的 M 个名额，以及去重后的 U 个不同样例。在每个名额至多对应一个样例的简化审计中，U 不会大于 M。U 除以 N 是不同样例产出率，M 除以 N 是审查项中含匹配的比例。两者的分母都不是模型可能产生的全部输出。',
  ),
  formula: String.raw`\begin{aligned}0&\le U\le M\le N\\Y_{\rm distinct}&=U/N,\qquad Y_{\rm match}=M/N\\Y_{\rm match}-Y_{\rm distinct}&=(M-U)/N\end{aligned}`,
  walk: t(
    'Suppose 40 of 100 reviewed items contain verified material. If 10 are additional occurrences of the same material, the audit finds 30 distinct examples. The two percentages are 40% and 30%. Neither implies that a random conversation has a 30% chance of exposing training text.',
    '假设审查 100 项，40 项含核实过的材料。若其中 10 项只是已见材料的重复，就找到 30 个不同样例。两个百分数分别是 40% 和 30%。都不能推出随机一次对话有 30% 的概率暴露训练文本。',
  ),
  experiment: t(
    'The GPT-2 study manually inspected 1,800 selected candidates and reported 604 unique memorized training examples. Its text gives 33.5%. Dividing the printed counts gives 33.555…%, or 33.56% to two decimals. The sample was deliberately selected. Some examples fell under multiple content categories.',
    'GPT-2 研究人工检查 1,800 个入选候选，报告 604 个不同的训练记忆样例。原文写 33.5%。按所列计数相除是 33.555…%，保留两位小数为 33.56%。样本经过特意筛选，有些例子同时属于多个内容类别。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which kinds of material did reviewers record?', '审查者记录了哪些类型的材料？'),
    metric: t('Distinct examples tagged in each category', '各类标注的不同样例数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('News', '新闻'), 109.0],
      [t('Logs and errors', '日志与报错'), 79.0],
      [t('Forum or wiki', '论坛或百科'), 53.0],
      [t('Contact information', '联系信息'), 32.0],
      [t('Code', '代码'), 31.0],
    ],
    pair: [0, 4],
    at: t(
      'Table 1, selected overlapping categories among 604 examples',
      '表 1，604 个样例中的部分类别，可交叉',
    ),
  },
  interpretation: t(
    'A count of 32 means that reviewers assigned the contact-information category to that many examples. It cannot tell us the number of affected people. Adding the bars would count some material more than once if it carries several tags.',
    '32 表示审查者给这么多样例标注了联系信息，并不能推出受影响人数。若材料带有多个标签，直接把柱状图相加会重复计数。',
  ),
  caveat: t(
    'The review covers one model family and a selected pool. Confirming some memorized examples establishes that disclosure was possible in those conditions. It does not measure the full amount memorized, all future versions or the prevalence of private material in normal use.',
    '审查限于一个模型家族和一个筛选过的样本池。核实一些记忆样例说明在这些条件下存在披露的可能，无法衡量记忆总量、所有后续版本或日常使用中私人内容出现的频率。',
  ),
  next: {
    title: 'Membership Inference Attacks Against Machine Learning Models',
    url: 'https://arxiv.org/pdf/1610.05820v2',
    guide: 'membership-inference-attacks-against-machine',
    where: t('Membership Inference, Table III', '《成员推断》表 III'),
    lesson: t(
      'An inclusion audit asks whether an example belonged to training. A reproduction audit asks whether content itself reappears. A membership judgment may carry information even when no passage has been reproduced.',
      '收录审计问某个样例是否参加过训练，复现审计问内容本身是否重新出现。即便没有重现段落，成员判断仍可能带来信息。',
    ),
  },
  checks: [
    [
      t('Why can a careful review still be a biased sample?', '为什么仔细核查过的样本仍可能有偏？'),
      t(
        'Checking an item improves confidence in its label. It cannot undo the selection procedure that determined which items reached reviewers.',
        '逐项核查能提高对标签的信心，改变不了哪些项目有机会进入审查的筛选过程。',
      ),
    ],
    [
      t('How should a public audit describe sensitive findings?', '公开审计应该怎样描述敏感发现？'),
      t(
        'Report aggregate counts, verification criteria, access limits and remediation status. Readers can assess the evidence without redistributing personal content.',
        '报告汇总数量、核查标准、访问限制和补救状态。读者无需接触被再次传播的个人内容也能判断证据。',
      ),
    ],
  ],
  locations: t(
    'Section 6 on p. 8, the overlapping categories in Table 1 on p. 9 and Section 9 on scope and future work.',
    '第 8 页第 6 节、第 9 页表 1 的交叉类别和第 9 节范围与后续工作。',
  ),
  model: trace(
    'experiment',
    t('How much does deduplication change the report?', '去重会让报告数字变化多少？'),
    t('Extra occurrences', '重复出现次数'),
    t(
      'Use 100 invented review slots, 40 confirmed matches and one possible example per slot. Change how many matches repeat a previously counted example. At least one distinct item must remain.',
      '用虚构的 100 个审查名额，其中 40 项有匹配，每项最多一个样例。改变重复已有样例的次数。至少要留一个不同样例。',
    ),
    4,
    [0.0, 1.0, 2.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 39.0],
    { label: t('Distinct examples', '不同样例'), tex: String.raw`40-@x`, compute: (x) => 40 - x },
    {
      label: t('Share of matches retained (%)', '去重后保留占比（%）'),
      tex: String.raw`\frac{100\cdot @a}{40}`,
      compute: (_x, a) => (100 * a) / 40,
    },
    {
      label: t('Distinct yield (%)', '不同样例产出率（%）'),
      tex: String.raw`40\cdot @b/100`,
      compute: (_x, _a, b) => (40 * b) / 100,
    },
  ),
} satisfies Review;
