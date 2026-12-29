import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'k-anonymity',
  edition: 'International Journal on Uncertainty, Fuzziness and Knowledge-based Systems, 2002',
  question: t(
    'How can a table with a thousand rows still have an anonymity group of one?',
    '一张有上千行的表，匿名组为什么还能只有一行？',
  ),
  baseline: t(
    'A publisher drops names and checks that every broad category occurs many times. The catch is that a combination of common values can still be rare. Sweeney’s proposal asks a concrete question about a proposed release. How many rows share each complete combination of fields that could link it to other records?',
    '发布者删掉姓名，确认每个大类都出现很多次。可常见值组合起来，仍可能十分罕见。斯威尼的方案让发布者对拟发布的表问一个具体问题。把可能和其他记录关联的字段合起来，每个完整组合各有多少行？',
  ),
  mechanism: t(
    'Call those fields the quasi-identifier Q. Project every row of table T onto Q. Rows with equal projections form an equivalence class. The largest k certified by this check is the size of the smallest occupied class. Count repeated rows with their multiplicities and specify Q before interpreting the result.',
    '把这些字段合称准标识符 Q。将表 T 每行投影到 Q。投影相同的行构成一个等价类。按这项检查能达到的最大 k 就是最小非空类的大小。重复行按出现次数计算，解读结果前先说明 Q。',
  ),
  formula: String.raw`\begin{aligned}n_q&=\sum_{r\in T}\mathbf1\{r[Q]=q\}\\k_\star&=\min_{q:n_q>0}n_q\\T\text{ satisfies }k\text{-anonymity}&\iff k_\star\ge k\end{aligned}`,
  walk: t(
    'A fictional table of 12 rows has groups of sizes 2, 4 and 6. The average group size is 4, yet the table passes only up to k = 2. Combining the first two categories creates groups of sizes 6 and 6. This changes what questions can still be answered from the table.',
    '一张虚构的表有 12 行，分组大小是 2、4、6。平均每组 4 行，最多却只能通过 k = 2。把前两类合并后，两组各有 6 行。合并也改变了用这张表还能回答哪些问题。',
  ),
  experiment: t(
    'Definition 3 is a property of published rows. Figure 2 illustrates k = 2. If a combination occurs at least twice, dropping a field can only preserve or merge its class. The converse fails. Frequent individual values need not form a frequent combination.',
    '定义 3 描述已发布表格的性质。图 2 展示 k = 2。一个组合若至少出现两次，去掉一个字段只会保留或合并原组。反过来不成立。单个值都常见，不保证组合也常见。',
  ),
  comparison: {
    kind: 'example',
    title: t('Which class sets the limit?', '哪个组决定了上限？'),
    metric: t('Rows per class', '各组行数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Group A', '甲组'), 2.0],
      [t('Group B', '乙组'), 4.0],
      [t('Group C', '丙组'), 6.0],
    ],
    pair: [0, 2],
    at: t(
      'Fictional partition of 12 rows before any categories are combined',
      '合并类别前，将虚构的 12 行分组',
    ),
  },
  interpretation: t(
    'For a proposed k of 3, one group fails and it contains 2 rows. That is one third of groups but only one sixth of rows. A release check has to protect even the smallest class.',
    '若要求 k 为 3，有一个组不达标，其中有 2 行。按组数是三分之一，按行数却只有六分之一。发布检查连最小的组也要顾及。',
  ),
  caveat: t(
    'A class can contain the same sensitive value in every row. The count then offers little protection against learning that value. Other releases, row order and unanticipated outside information also matter. No universal probability of identification follows from k alone.',
    '同一组内的敏感值可能完全一样，这时计数几乎不能防止人们知道那个值。其他版本的发布、行序和未预见的外部信息也会影响结果。仅凭 k 推不出通用的身份识别概率。',
  ),
  next: {
    title: 'Robust De-anonymization of Large Datasets',
    url: 'https://arxiv.org/pdf/cs/0610105v2',
    guide: 'robust-de-anonymization-large-datasets',
    where: t(
      'Robust De-anonymization, Section 5 on release scope',
      '《稳健去匿名化》第 5 节的发布范围讨论',
    ),
    lesson: t(
      'The later paper asks what a sparse history might reveal when outside information is uncertain. Compare that concern with the much narrower promise for a named set of columns in one release.',
      '后来的论文讨论外部信息不确定时，稀疏的历史记录可能暴露什么。这里的承诺要窄得多，只覆盖一次发布中指定的列。',
    ),
  },
  checks: [
    [
      t(
        'If every column value appears twice, is k = 2 assured?',
        '每一列里的每个值都出现两次，就有 k = 2 吗？',
      ),
      t(
        'Consider all four pairs of two binary columns, once each. Each individual value appears twice, but each pair occurs only once.',
        '两列都取二元值，四种配对各出现一次。每个单值出现两次，每个组合却只有一次。',
      ),
    ],
    [
      t(
        'Does deleting a row always help privacy under this check?',
        '用这项标准衡量，删一行总能改善隐私吗？',
      ),
      t(
        'Removing one of two rows from the smallest group leaves a singleton. Recheck the final released table after any filtering.',
        '最小组原有两行，删去一行就只剩单行。每次过滤后都要重新检查最终发布表。',
      ),
    ],
  ],
  locations: t(
    'Definition 3 on p. 8, Figure 2 and Example 3 on p. 9, Section 4 on release risks.',
    '第 8 页定义 3、第 9 页图 2 和例 3，以及第 4 节发布风险。',
  ),
  model: trace(
    'argument',
    t('How many rows fall short of a proposed k?', '有多少行所在的组达不到要求？'),
    t('Required k', '要求的 k'),
    t(
      'Keep the three group sizes at 2, 4 and 6. Raise the release threshold and count every row in a group smaller than that threshold.',
      '三组大小保持为 2、4、6。提高发布门槛，把低于门槛的组内所有行都算进去。',
    ),
    2,
    [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
    {
      label: t('Rows in failing A', '甲组未达标行'),
      tex: String.raw`2\mathbf1[@x>2]`,
      compute: (x) => (x > 2 ? 2 : 0),
    },
    {
      label: t('Rows in failing B', '乙组未达标行'),
      tex: String.raw`4\mathbf1[@x>4]`,
      compute: (x, _a) => (x > 4 ? 4 : 0),
    },
    {
      label: t('Total affected rows', '受影响总行数'),
      tex: String.raw`@a+@b+6\mathbf1[@x>6]`,
      compute: (x, a, b) => a + b + (x > 6 ? 6 : 0),
    },
  ),
} satisfies Review;
