import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'datasheets-datasets',
  edition: 'CACM 2021 · arXiv 1803.09010v8',
  question: t(
    'What would you need to know before reusing a dataset with 95% accuracy?',
    '复用一份声称准确率为 95% 的数据集前，要先问什么？',
  ),
  baseline: t(
    'A dataset does not have an accuracy score on its own. Imagine a classifier evaluated on the records that had labels. A high score can hide a large unexamined slice. A datasheet helps you reconstruct how a collection came to exist, what was excluded and who can explain an unusual version.',
    '数据集本身没有一个独立的准确率。假设分类器只在有标签的记录上评测，高分就可能遮住一大块未检查的数据。数据集说明书帮助人们追溯集合怎么形成、什么被排除，以及遇到特殊版本时该找谁解释。',
  ),
  mechanism: t(
    'The questions follow seven stages. Start with motivation and composition. Record collection and then preprocessing, cleaning or labeling. State uses, distribution arrangements and maintenance. For a worked example, suppose N records have predictions and only n have verified labels. If c checked predictions are correct, the other N − n could all be wrong or all be right.',
    '问题沿七个阶段展开。先写动机和构成，再写采集，以及预处理、清洗或标注。接着说明用途、分发安排与维护。举个例子，N 条记录都有预测，只有 n 条有核实的标签。已检查部分答对 c 条，其余 N − n 条可能全错，也可能全对。',
  ),
  formula: String.raw`\begin{aligned}a_{\rm checked}&=c/n,\quad 0<n\le N\\c/N&\le a_{\rm all}\le(c+N-n)/N\\\text{width}&=1-n/N\end{aligned}`,
  walk: t(
    'A collection contains 1,000 records. Of 800 checked predictions, 760 are correct. The reported 95% applies to the checked slice. Across the full collection the rate can be as low as 76% or as high as 96%. The width comes entirely from the 200 missing outcomes.',
    '一份集合有 1,000 条记录，检查了 800 条预测，正确 760 条。报告的 95% 只适用于已查部分。整个集合的比率最低可到 76%，最高可到 96%。区间宽度完全来自未核实的 200 条结果。',
  ),
  experiment: t(
    'Over roughly two years the authors revised the questions with feedback. They report that product teams answered legal and ethical questions more often when those appeared beside the relevant stages. The paper presents a workflow and observations from its development. The bounds here illustrate why a composition question matters.',
    '作者用约两年根据反馈修改问题。他们报告，把法律和伦理问题放到相关阶段旁边后，产品团队更常作答。论文提出一套工作流程并记录开发中的观察。这里的上下界用来说明构成问题为什么值得问。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'How wide is the uncertainty left by missing labels?',
      '缺标签会留下多宽的不确定范围？',
    ),
    metric: t('Possible accuracy span in percentage points', '可能的准确率跨度（百分点）'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('500 checked', '已查 500 条'), 50.0],
      [t('800 checked', '已查 800 条'), 20.0],
      [t('950 checked', '已查 950 条'), 5.0],
      [t('1,000 checked', '已查 1,000 条'), 0.0],
    ],
    pair: [0, 3],
    at: t(
      'Worst-case bounds on 1,000 predictions with no assumption about missing labels',
      '共 1,000 个预测，不假设标签为何缺失，取最坏情形界',
    ),
  },
  interpretation: t(
    'Every additional 10 verified labels narrows the span by one point regardless of the answers. This is an identification interval over a fixed collection. It does not quantify sampling uncertainty about future cases.',
    '每多核实 10 条，范围就缩小一个百分点，和答对多少无关。这是对固定集合可确定的范围，无法量化对未来样本的抽样不确定性。',
  ),
  caveat: t(
    'Documentation alone cannot establish valid consent or remove a selection bias. A continuously changing dataset can outgrow a static description. Tie claims to a snapshot, record what changed and give a route for corrections.',
    '文档本身既不能证明同意有效，也不能消除选择偏差。持续变化的数据集会让静态描述很快过时。要把结论绑定到快照，记录变更并留下纠错渠道。',
  ),
  next: {
    title: 'Model Cards for Model Reporting',
    url: 'https://arxiv.org/pdf/1810.03993v2',
    guide: 'model-cards-model-reporting',
    where: t('Model Cards, Section 4 on evaluation data', '《模型卡》第 4 节评测数据'),
    lesson: t(
      'A datasheet follows a data release through its life. The model card should name which version and slice supported each number, including any extra filtering done by the evaluator.',
      '数据集说明书跟踪一次数据发布的全生命周期。模型卡应说明每个数字用的版本和子集，还要列出评测者做过的额外过滤。',
    ),
  },
  checks: [
    [
      t(
        'Could the 95% checked score be generalized if labels were missing at random?',
        '若标签随机缺失，已查部分的 95% 可以推广吗？',
      ),
      t(
        'A representative random verification sample supports estimation with sampling uncertainty. One needs evidence about the sampling process before replacing the worst-case interval with an estimate.',
        '有代表性的随机核验样本可以支持带抽样不确定性的估计。用估计值取代最坏情形界前，要先有抽样过程的证据。',
      ),
    ],
    [
      t('Why keep the old datasheet after a correction?', '更正后为什么还要保留旧版说明书？'),
      t(
        'A published experiment may depend on the old labels. Keeping both versions and a change record lets readers separate a data correction from a model change.',
        '已发表实验可能依赖旧标签。两版说明与变更记录都保留，读者才能区分数据修正与模型变化。',
      ),
    ],
  ],
  locations: t(
    'Section 2 on pp. 3–4, the seven stages and composition questions in Section 3, maintenance and discussion on pp. 10–11.',
    '第 3–4 页第 2 节、第 3 节七阶段及构成问题、第 10–11 页维护与讨论。',
  ),
  model: trace(
    'argument',
    t('What could the missing labels change?', '缺失标签能让结论变多少？'),
    t('Verified records', '核实记录数'),
    t(
      'Take snapshots of 1,000 predictions with a constant 95% checked accuracy. Vary the count checked. The first two values are the lowest and highest possible full-set percentages.',
      '取含 1,000 条预测的不同快照，已查准确率固定 95%。改变核查条数。前两项是全集可能的最低和最高百分数。',
    ),
    7,
    [100.0, 200.0, 300.0, 400.0, 500.0, 600.0, 700.0, 800.0, 900.0, 940.0, 980.0, 1000.0],
    {
      label: t('Minimum accuracy (%)', '最低准确率（%）'),
      tex: String.raw`100\cdot0.95\cdot @x/1000`,
      compute: (x) => 0.095 * x,
    },
    {
      label: t('Maximum accuracy (%)', '最高准确率（%）'),
      tex: String.raw`@a+\frac{1000-@x}{10}`,
      compute: (x, a) => a + (1000 - x) / 10,
    },
    {
      label: t('Span in points', '跨度（百分点）'),
      tex: String.raw`@b-@a`,
      compute: (_x, a, b) => b - a,
    },
  ),
} satisfies Review;
