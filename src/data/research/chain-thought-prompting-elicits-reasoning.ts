import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'chain-thought-prompting-elicits-reasoning',
  edition: 'arXiv 2201.11903v1',
  question: t('What does writing an intermediate quantity buy?', '写出中间量有什么用？'),
  baseline: t(
    'A delivery company moves three crates, each holding eight boxes. The customer returns five boxes. Writing “24 boxes” before subtraction fixes both the operation and the unit. Would a longer response alone have the same effect on a model?',
    '快递公司送了三筐货，每筐八盒，顾客退回五盒。先写“24 盒”，就同时确定了运算和单位。对模型来说，单纯把回答写长也有这种效果吗？',
  ),
  mechanism: t(
    'The demonstrations put a short worked solution z between question x and answer y. A decoder can then condition each answer token on the intermediate text. The equation sums over possible solutions. Generating one sequence follows one route through this sum. The text can contain mistakes even when the final answer is correct.',
    '示例在问题 x 和答案 y 之间放一段解题过程 z。解码器预测答案时能读到这些中间文字。下式对可能的解法求和，生成一条序列只经过其中一条路线。即使最后答对，中间文字仍可能有错。',
  ),
  formula: String.raw`p(y\mid x)=\sum_z p(z\mid x)\,p(y\mid x,z)`,
  walk: t(
    'Three crates times eight boxes gives 24 boxes. Subtract 5 to get 19 boxes. At 2 kg per box that is 38 kg. Subtracting 5 from 3 before multiplying mixes units. This is the kind of local error a written example lets a reader find.',
    '三筐各八盒是 24 盒。减 5 得 19 盒。每盒 2 千克，共 38 千克。若先从 3 中减 5 再乘，就混淆了单位。写出过程能让读者定位这种局部错误。',
  ),
  experiment: t(
    'In the first preprint, Table 2 compares prompting variants for the 137-billion-parameter decoder. Five seeds change the order of few-shot examples. On MultiArith, standard prompting yields 7.6 ± 0.4% and the worked format 45.0 ± 1.6%. The spreads are standard deviations across those orders. GSM8K goes from 6.3% to 14.8%.',
    '第一版预印本的表 2 对照 1,370 亿参数解码器的提示变体。五个随机种子改变少样本示例顺序。MultiArith 上普通提示为 7.6 ± 0.4%，写出过程为 45.0 ± 1.6%。波动是不同顺序间的标准差。GSM8K 则从 6.3% 升到 14.8%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does the position of the work matter?', '解题过程放在哪里重要吗？'),
    metric: t('MultiArith accuracy', 'MultiArith 准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Standard', '普通'), 7.6],
      [t('Equation only', '仅列式'), 5.7],
      [t('Extra compute', '只加计算'), 7.7],
      [t('Answer first', '先给答案'), 7.6],
      [t('Work first', '先写过程'), 45.0],
    ],
    pair: [0, 4],
    at: t('Version 1, Table 2, means for MultiArith', '第 1 版表 2，MultiArith 均值'),
  },
  interpretation: t(
    'Moving the explanation after the answer leaves the mean at 7.6. An autoregressive decoder cannot condition an earlier answer on later words. The equation-only row also cautions against crediting the gain entirely to an arithmetic expression.',
    '解释移到答案后，均值仍为 7.6。自回归解码器不能利用后写的词预测先前的答案。只列公式那一行也说明，不能把收益全归给算式。',
  ),
  caveat: t(
    'Order variation is narrower than variation across authors, tasks or prompts. A generated explanation is observable output. Accuracy alone cannot establish that it faithfully describes the model’s internal computation.',
    '打乱顺序只覆盖很小一部分变化，换作者、题型或提示还会变。生成解释属于可观察输出，单凭准确率无法判断它是否忠实描述了内部计算。',
  ),
  next: {
    title: 'Self-Consistency Improves Chain of Thought Reasoning in Language Models',
    url: 'https://arxiv.org/pdf/2203.11171v1',
    guide: 'self-consistency-improves-chain-thought',
    where: t('Self-Consistency, Sections 2 and 3.2', '自洽性研究，第 2 和 3.2 节'),
    lesson: t(
      'Wang and colleagues sample several solutions and count final answers. This approximates a vote over paths instead of committing to the first completion.',
      'Wang 等人采样多个解法，按最终答案计票，从押注第一次生成转为跨路径投票。',
    ),
  },
  checks: [
    [
      t(
        'Does the rise from 7.6 to 45.0 mean 37.4% more correct?',
        '从 7.6 升到 45.0，能说相对提高 37.4% 吗？',
      ),
      t(
        'The subtraction gives 37.4 percentage points. Relative improvement would divide the difference by 7.6.',
        '相减得 37.4 个百分点。相对增幅还要把差值除以 7.6。',
      ),
    ],
    [
      t('Could two mistakes cancel?', '两处错误会抵消吗？'),
      t(
        'Yes. Counting 25 boxes and subtracting 6 still gives 19. Checking the final count alone misses both mistakes.',
        '会。错数成 25 盒，再错减 6，仍得 19。只核对结果会漏掉两处错。',
      ),
    ],
  ],
  locations: t(
    'Pages 2–4 on prompts, scale and Table 2. Section 6 on limitations. Values refer to v1.',
    '第 2–4 页的提示、规模与表 2，第 6 节的局限。采用第 1 版数值。',
  ),
  model: trace(
    'experiment',
    t('When can you subtract the returns?', '在哪一步才能扣掉退货？'),
    t('Crates', '筐数'),
    t(
      'A teaching problem with 8 boxes per crate, 5 boxes returned and 2 kg per box. Track the unit after each operation.',
      '教学题。每筐 8 盒，退 5 盒，每盒 2 千克。逐步核对单位。',
    ),
    2,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    { label: t('Boxes delivered', '送达盒数'), tex: String.raw`8\times @x`, compute: (x) => 8 * x },
    { label: t('Boxes kept', '留下盒数'), tex: String.raw`@a-5`, compute: (_x, a) => a - 5 },
    {
      label: t('Mass in kg', '质量（千克）'),
      tex: String.raw`2\times @b`,
      compute: (_x, _a, b) => 2 * b,
    },
  ),
} satisfies Review;
