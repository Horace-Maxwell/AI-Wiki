import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'self-consistency-improves-chain-thought',
  edition: 'arXiv 2203.11171v1',
  question: t('When do three imperfect answers beat one?', '三个不完美的答案什么时候能胜过一个？'),
  baseline: t(
    'A decoder can find several plausible beginnings to the same problem. Greedy decoding commits to one. Several different solutions might lead to the same final number even if none of them is the single most likely text.',
    '同一道题可能有好几个合理的开头。贪心解码只选一个。不同解法即使都不是最可能的完整文本，也可能收敛到同一个数字。',
  ),
  mechanism: t(
    'Keep the model and examples fixed. Sample m completions, extract each final answer aⱼ, then count exact agreement after normalization. Select the answer with the most votes. This estimates answer mass under the sampling procedure. A winning answer need only have a plurality when there are several alternatives.',
    '固定模型与示例，采样 m 份解答，提取末尾答案 aⱼ，按统一格式计票。选票数最多的答案，相当于估计给定采样方式下的答案概率质量。有多个选项时，最高票未必过半。',
  ),
  formula: String.raw`\hat a=\arg\max_a\sum_{j=1}^m\mathbf1[a_j=a]`,
  walk: t(
    'For three independent binary decisions with success probability p, a correct majority comes from exactly two successes or all three. There are three places for the lone mistake. The probability is 3p²(1 − p) + p³. At p = 0.7 this gives 0.441 + 0.343 = 0.784. Real mistakes can be correlated.',
    '三次独立二元判断，每次成功概率为 p。多数答对包括恰好两次正确或全对。唯一的错误有三个位置，所以概率为 3p²(1 − p) + p³。p = 0.7 时是 0.441 + 0.343 = 0.784。真实错误可能相关。',
  ),
  experiment: t(
    'The first preprint uses a 137-billion-parameter LaMDA-PT model for the main results and eight worked examples for the arithmetic tasks. It samples at temperature 0.5 with the top 40 tokens. Section 3.2 averages ten runs and studies 1, 5, 10, 20 and 40 outputs. Table 2 compares final answer accuracy with a single greedy path.',
    '第一版预印本的主实验用 1,370 亿参数的 LaMDA-PT，算术任务给八个带过程的例子。温度为 0.5，保留前 40 个词元。第 3.2 节平均十次运行，考查 1、5、10、20、40 份输出。表 2 与单条贪心路径比最终答案准确率。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How big was the vote’s advantage on MultiArith?',
      '在 MultiArith 上投票多得了多少分？',
    ),
    metric: t('Answer accuracy', '答案准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Greedy', '贪心'), 51.8],
      [t('Self-consistency', '自洽投票'), 75.7],
    ],
    pair: [0, 1],
    at: t('Table 2, MultiArith, same study and prompts', '表 2，MultiArith，同一研究与提示'),
  },
  interpretation: t(
    'The gain is 23.9 percentage points. On SVAMP it is 53.3 − 38.9 = 14.4. Both comparisons spend extra generation work. A top-40 vocabulary filter and 40 generated solutions are separate choices.',
    '提升为 23.9 个百分点。SVAMP 上为 53.3 − 38.9 = 14.4。两者都多花了生成开销。每步保留前 40 个词与整题生成 40 份解答，是两个不同的选择。',
  ),
  caveat: t(
    'If every path repeats the same misconception, the votes add confidence without information. A text task with many valid phrasings also needs an answer equivalence rule before votes mean anything.',
    '若每条路径都重复同一误解，票数只增加信心，没增加信息。自由文本有多种正确表达，计票前还需要答案等价规则。',
  ),
  next: {
    title: 'Chain of Thought Prompting Elicits Reasoning in Large Language Models',
    url: 'https://arxiv.org/pdf/2201.11903v1',
    guide: 'chain-thought-prompting-elicits-reasoning',
    where: t(
      'Worked prompting, Table 2 of the January 2022 preprint',
      '带过程提示，2022 年 1 月预印本表 2',
    ),
    lesson: t(
      'The earlier ablation changes what a demonstration contains. This paper changes decoding. Compare within each table. The greedy baseline here and the earlier worked score were measured in separate experiments.',
      '早期消融改变示例内容，本篇改变解码。应在各自表内比较。这里的贪心基线和早期的带过程得分来自两次实验。',
    ),
  },
  checks: [
    [
      t('What changes at p = 0.5 in the binary illustration?', '二元例子里 p = 0.5 时怎样？'),
      t(
        'By symmetry the majority is correct half the time. Below that threshold a majority of independent voters amplifies the wrong tendency.',
        '由对称性，多数正确的概率为一半。低于这个阈值时，独立投票的多数反而放大错误倾向。',
      ),
    ],
    [
      t('Can four votes out of ten win?', '十票中只有四票也能胜出吗？'),
      t(
        'Yes. Counts of 4, 3 and 3 give a unique winner. This is different from the binary example.',
        '能。票数为 4、3、3 时胜者唯一。这和二元例子不同。',
      ),
    ],
  ],
  locations: t('Sections 2 and 3.1–3.2, Table 2 and Figure 2.', '第 2、3.1–3.2 节，表 2 与图 2。'),
  model: trace(
    'experiment',
    t('Will voting help at this accuracy?', '这个正确率下投票有用吗？'),
    t('Single-vote accuracy', '单票正确概率'),
    t(
      'Three independent voters face a binary choice. They have the same probability of being right. This simplifying assumption can fail for sampled text.',
      '三个独立投票者做二选一判断，正确概率相同。对采样文本，这个简化假设可能不成立。',
    ),
    7,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Exactly two correct', '恰好两票正确'),
      tex: String.raw`3\cdot @x^2(1-@x)`,
      compute: (x) => 3 * x * x * (1 - x),
    },
    {
      label: t('All three correct', '三票全对'),
      tex: String.raw`@x^3`,
      compute: (x, _a) => x ** 3,
    },
    {
      label: t('Majority correct', '多数正确'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
