import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'let-s-verify-step-step',
  edition: 'arXiv 2305.20050v1',
  question: t(
    'If the last line is correct, how do you spot a lucky mistake?',
    '末行答案正确，怎么找出侥幸抵消的错误？',
  ),
  baseline: t(
    'A solver can lose a minus sign twice and land on the expected number. An outcome label treats that solution as successful. A process label can point to the first step that stopped following from the previous ones.',
    '解题时漏掉两次负号，最后可能正好答对。结果标签会让这条解法过关。过程标签却能指向第一处无法从上文推出的步骤。',
  ),
  mechanism: t(
    'Train a reward model to evaluate each step given the problem and the solution so far. The annotators distinguish positive, negative and neutral steps and stop at the first error. To rank completed solutions the authors multiply step correctness probabilities pₜ. Adding log probabilities yields the same ordering for positive factors and avoids numerical underflow.',
    '奖励模型根据题目和已有解答逐步评分。标注分正、负、中性，到首个错误为止。给完整解法排序时，作者把各步正确概率 pₜ 相乘。各因子为正时，改成对数相加，排序不变，还能避免数值下溢。',
  ),
  formula: String.raw`S(z)=\prod_{t=1}^T p_t,\qquad\log S(z)=\sum_{t=1}^T\log p_t`,
  walk: t(
    'Scores of 0.9, 0.5 and 0.9 give a product of 0.405, even though the last step looks strong. Three scores of 0.8 give 0.512. The second solution wins. The middle score in the first solution would need to exceed 0.512/0.81 ≈ 0.6321 to reverse that order.',
    '三步分数为 0.9、0.5、0.9，末步虽高，乘积只有 0.405。另一份解答三步都是 0.8，乘积为 0.512，后者胜。第一份解答的中间分要超过 0.512/0.81 ≈ 0.6321 才能反超。',
  ),
  experiment: t(
    'The authors use 4,500 original MATH test problems in the training pool and reserve the other 500 for evaluation. Figure 3 ranks up to 1,860 generated solutions per held-out problem. It measures whether the selected answer is correct. The process model uses step labels. The outcome model scores the completed solution at the final token.',
    '作者把原 MATH 测试集中的 4,500 题纳入训练池，余下 500 题留作评估。图 3 对每道留出题最多生成 1,860 个候选，再看选中的答案是否正确。过程模型用步骤标签，结果模型在最后一个词元给整份解答打分。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Who picks a correct solution most often?', '谁更常选中正确解答？'),
    metric: t('Problems solved', '解题成功率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Vote', '投票'), 69.6],
      [t('Outcome', '结果监督'), 72.4],
      [t('Process', '过程监督'), 78.2],
    ],
    pair: [0, 2],
    at: t('Figure 3, best of 1,860, MATH holdout', '图 3，MATH 留出题，每题 1,860 选一'),
  },
  interpretation: t(
    'The process model beats the outcome model by 5.8 points in this search. Table 1 uses a separate set of 234 questions, with 72.9% versus 63.8%. Neither comparison means a single unfiltered generation solves 78.2%.',
    '这次搜索中过程模型胜过结果模型 5.8 个百分点。表 1 另用 234 题，结果为 72.9% 对 63.8%。两处都不意味着直接生成一次就能答对 78.2%。',
  ),
  caveat: t(
    'Different annotation budgets complicate a pure supervision comparison. Multiplication can penalize longer solutions, and correlated errors can make the product poorly calibrated. Section 6.3 also discusses possible pretraining overlap.',
    '标注预算不同，难以单独隔离监督方式。乘积可能惩罚较长的解答，错误相关还会使分数校准不佳。第 6.3 节另谈预训练重叠风险。',
  ),
  next: {
    title: 'Self-Consistency Improves Chain of Thought Reasoning in Language Models',
    url: 'https://arxiv.org/pdf/2203.11171v1',
    guide: 'self-consistency-improves-chain-thought',
    where: t('Self-Consistency, Section 2 and Table 2', '自洽性研究，第 2 节与表 2'),
    lesson: t(
      'Voting uses agreement among final answers. A step verifier can prefer a minority solution if its intermediate transitions score highly. Those choices need different kinds of supervision.',
      '投票依赖最终答案的一致性。逐步验证器却能因为中间步骤更可靠而选中少数派。两种选择所需的监督不同。',
    ),
  },
  checks: [
    [
      t('Does adding a step with score 1 change a product?', '多加一步，得分为 1，乘积变吗？'),
      t(
        'No. A step scored 0.99 does lower the product, even if a reader thinks it merely restates a fact.',
        '不变。但多一步 0.99 会让乘积降低，哪怕它只是在重述事实。',
      ),
    ],
    [
      t('What if every candidate has the same wrong answer?', '所有候选都给同一个错误答案呢？'),
      t(
        'Ranking cannot supply a missing correct candidate. The generator limits what selection can recover.',
        '排序无法凭空补上正确候选。生成器决定了筛选能挽回多少。',
      ),
    ],
  ],
  locations: t(
    'Pages 4–6 on labels, holdout and aggregation. Figure 3, Table 1 and Section 6.3.',
    '第 4–6 页的标注、留出集和聚合，图 3、表 1 与第 6.3 节。',
  ),
  model: trace(
    'experiment',
    t('Can one weak step change the winner?', '中间一步偏弱，会让哪一份解答胜出？'),
    t('Middle step probability', '中间步骤概率'),
    t(
      'Compare three steps scored 0.9, p, 0.9 with three steps each scored 0.8. Positive margin favors the first solution.',
      '比较第一份的 0.9、p、0.9 与第二份的三个 0.8。差值为正时第一份胜。',
    ),
    3,
    [0.0, 0.1, 0.3, 0.5, 0.6, 0.65, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('First product', '第一份乘积'),
      tex: String.raw`0.9\cdot @x\cdot0.9`,
      compute: (x) => 0.9 * x * 0.9,
    },
    {
      label: t('Second product', '第二份乘积'),
      tex: String.raw`0.8^3`,
      compute: (_x, _a) => 0.8 ** 3,
    },
    {
      label: t('First minus second', '第一份减第二份'),
      tex: String.raw`@a-@b`,
      compute: (_x, a, b) => a - b,
    },
  ),
} satisfies Review;
