import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'tree-thoughts',
  edition: 'arXiv 2305.10601v1',
  question: t('Why keep five unfinished solutions instead of one?', '为什么保留五条没算完的解法？'),
  baseline: t(
    'In the Game of 24 a plausible first operation can leave an impossible remainder. A language model that writes one completed answer has no explicit list of alternatives to revisit. Tree of Thoughts keeps partial solutions as search states.',
    '算 24 点时，第一步很合理，余下的数却可能凑不出结果。模型若一次写完答案，手头便没有一份明确的备选方案。思维树把未完成的解法当作搜索状态保存。',
  ),
  mechanism: t(
    'For each state propose legal continuations. Ask a model to evaluate whether each new state can still reach the target. In the breadth-first version keep up to b high-scoring states at each depth. A state records the numbers still available and the operations that produced them. The estimate V can make mistakes. The final equation can be checked exactly.',
    '对每个状态提出合法后继，请模型估计新状态还能否达到目标。广度优先版本每层最多保留评分较高的 b 个状态。状态记录还可用的数和此前运算。估值 V 可能出错，最后的等式却能精确核对。',
  ),
  formula: String.raw`S_{t+1}=\operatorname{Top}_b\!\left(\bigcup_{s\in S_t}G(s),V\right)`,
  walk: t(
    'With 1, 3, 4 and 6, try 3 ÷ 4 = 0.75. The remaining numbers are 1, 6 and 0.75. Then 1 − 0.75 = 0.25, and 6 ÷ 0.25 = 24. A rule that prunes every fractional intermediate would lose this route immediately.',
    '拿 1、3、4、6 试算。先做 3 ÷ 4 = 0.75，还剩 1、6、0.75。再算 1 − 0.75 = 0.25，最后 6 ÷ 0.25 = 24。若见到非整数中间值就剪枝，第一步便会丢掉这条路。',
  ),
  experiment: t(
    'The authors use GPT-4 on 100 relatively difficult games indexed 901–1,000 in a list ordered by human solving time. A valid expression must use each input exactly once and equal 24. The search makes three arithmetic moves and asks for feasibility judgments. Table 2 contrasts different branching and sampling choices.',
    '作者用 GPT-4 做 100 道较难的题，按人类解题时间排序后取编号 901–1,000。合法表达式要把每个数各用一次，结果等于 24。搜索分三次运算，期间让模型评估可行性。表 2 对照不同分支数和采样方式。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How many games ended in a valid equation?', '多少局能写出合法等式？'),
    metric: t('Game success rate', '解题成功率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('CoT', 'CoT'), 4.0],
      [t('Vote, 100', '投票 100 次'), 9.0],
      [t('Search b = 1', '搜索 b = 1'), 45.0],
      [t('Search b = 5', '搜索 b = 5'), 74.0],
    ],
    pair: [0, 3],
    at: t('Table 2, Game of 24, selected policies', '表 2，24 点，选列策略'),
  },
  interpretation: t(
    'Increasing search width from 1 to 5 gains 29 points. Accepting any correct answer among 100 ordinary worked samples would instead score 49%. An oracle that recognizes success and a vote that must pick one answer use different information.',
    '搜索宽度从 1 到 5，多出 29 个百分点。若普通带过程采样 100 次，任一次答对就算过，得分为 49%。知道哪次正确的判定器和必须选一个答案的投票使用了不同信息。',
  ),
  caveat: t(
    'More branches cost model calls and evaluation tokens. A poor heuristic can eliminate a solution that extra depth would have found. The results do not imply that a width of 5 is optimal on other tasks.',
    '更多分支要花费调用次数和评价词元。估值不准会提前淘汰往下搜索本能找到的解。无法推出宽度 5 在其他任务也最优。',
  ),
  next: {
    title: 'Self-Consistency Improves Chain of Thought Reasoning in Language Models',
    url: 'https://arxiv.org/pdf/2203.11171v1',
    guide: 'self-consistency-improves-chain-thought',
    where: t('Self-Consistency, Section 2 and Figure 2', '自洽性研究，第 2 节与图 2'),
    lesson: t(
      'Self-consistency groups complete answers. Tree search spends effort ranking partial states before the final expression exists. Ask when a reliable intermediate check is available.',
      '自洽性研究聚合完整答案。树搜索在最终表达式出现前就给部分状态排序。可先问中途能否可靠判断。',
    ),
  },
  checks: [
    [
      t(
        'Can two different expressions represent the same search state?',
        '两个不同表达式可以代表同一个搜索状态吗？',
      ),
      t(
        'For feasibility, the same multiset of remaining values permits the same arithmetic continuations. Keep the histories if you need to reconstruct both expressions.',
        '若只看可行性，剩余数值连同重复次数相同，就能接相同运算。若要恢复两个表达式，还得保留各自历史。',
      ),
    ],
    [
      t('If b = 1, is this ordinary greedy token decoding?', 'b = 1 就是普通词元贪心解码吗？'),
      t(
        'No. It can evaluate several whole operations before retaining one. A single token is a much smaller decision unit.',
        '不是。它可以评估若干完整运算再留一个。一个词元是更小的决策单位。',
      ),
    ],
  ],
  locations: t(
    'Section 4.1, Figure 2 and Table 2. Section 6 on cost.',
    '第 4.1 节，图 2、表 2。成本见第 6 节。',
  ),
  model: trace(
    'experiment',
    t('How fast does a wider search spend its budget?', '搜索加宽后，预算消耗有多快？'),
    t('Search width b', '搜索宽度 b'),
    t(
      'Suppose each surviving state proposes 6 children at each of 3 levels. Keep at most b ≤ 6 states per level. Count proposed children, with no deduplication or early stop.',
      '假定有 3 层，每个保留状态每层提出 6 个后继，每层最多保留 b ≤ 6 个。不去重、不提前停止，统计提出过的后继。',
    ),
    4,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
    { label: t('First expansion', '第一层候选'), tex: String.raw`6`, compute: (_x) => 6 },
    {
      label: t('Each later level', '后续每层'),
      tex: String.raw`6\cdot @x`,
      compute: (x, _a) => 6 * x,
    },
    {
      label: t('Total proposals', '候选总数'),
      tex: String.raw`@a+2\cdot @b`,
      compute: (_x, a, b) => a + 2 * b,
    },
  ),
} satisfies Review;
