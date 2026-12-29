import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'programming-computer-playing-chess',
  edition: 'Philosophical Magazine, 1950',
  question: t(
    'Why can one more look ahead cost thirty times the work?',
    '多看半回合，为什么可能多花三十倍工夫？',
  ),
  baseline: t(
    'A chess player can take a free-looking piece, yet the opponent might capture a more valuable one in reply. A program needs a way to compare move sequences while assuming the other side tries to spoil its plan. Shannon maps out two choices about where to stop and which replies deserve attention.',
    '棋手可以吃掉一个看似白送的子，对方却可能回吃更重要的子。程序比较走法序列时得假定对手会破坏自己的计划。香农讨论两件事，在哪里停下，以及哪些应手值得细看。',
  ),
  mechanism: t(
    'Measure one ply as one side moving once. Let f evaluate a leaf from White’s perspective. Back up the largest child value on White’s turn and the smallest on Black’s. Stop earlier at terminal outcomes. In a uniform tree with branching factor b, exactly d plies give b to the power d leaves, before counting any work at internal nodes.',
    '一方走一次算一个半回合。用 f 从白方视角评价叶子。轮白方时把子节点最大值向上传，轮黑方时传最小值。终局要提前结算。每层分支数固定为 b 时，恰好向下 d 个半回合有 b 的 d 次方个叶子，还没算内部节点的工作。',
  ),
  formula: String.raw`\begin{aligned}V_0(s)&=f(s),\quad L_d=b^d\\V_d(s)&=\begin{cases}\max_a V_{d-1}(s_a)&\text{White}\\\min_a V_{d-1}(s_a)&\text{Black}\end{cases}\end{aligned}`,
  walk: t(
    'White’s first move gives Black a choice between values 9 and −2. The second move gives Black 3 and 4. Take the worse reply on each branch to get −2 and 3. White chooses the second branch. The tempting 9 depends on cooperation.',
    '白方第一种走法让黑方可以选 9 或 −2，第二种让黑方可以选 3 或 4。各支取对白方较坏的结果，得到 −2 与 3。白方选第二支。诱人的 9 需要对手配合。',
  ),
  experiment: t(
    'Type A explores every legal line to a fixed depth. Shannon estimates around 30 legal moves per position and rounds three moves per side to about a billion evaluations. At an optimistic microsecond each, that exceeds 16 minutes. Type B prioritizes forcing variations and aims to evaluate quieter positions. This is a design argument without a reported tournament.',
    'A 型穷举合法线路到固定深度。香农估每个局面约 30 个合法走法，把双方各走三步粗估为约十亿次评价。即便乐观地按每次一微秒算，也超过 16 分钟。B 型优先考虑强制变化，尽量在平静局面评价。文章讨论设计，没有报告比赛成绩。',
  ),
  comparison: {
    kind: 'example',
    title: t('How quickly do the leaf counts grow?', '叶子数增加有多快？'),
    metric: t('Leaf evaluations', '叶子评价次数'),
    unit: '',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('2 plies', '2 个半回合'), 900.0],
      [t('3 plies', '3 个半回合'), 27000.0],
      [t('4 plies', '4 个半回合'), 810000.0],
      [t('5 plies', '5 个半回合'), 24300000.0],
      [t('6 plies', '6 个半回合'), 729000000.0],
    ],
    pair: [0, 4],
    at: t(
      'Uniform 30-way tree, leaf count only, no pruning or repeated states',
      '均匀 30 叉树，只计叶子，不剪枝也不合并重复状态',
    ),
  },
  interpretation: t(
    'The exact teaching tree takes 729 seconds at one million leaves per second, or 12.15 minutes. Shannon’s rounded billion takes about 16.7 minutes. The gap comes from rounding an estimate that is repeatedly multiplied.',
    '示例树按每秒一百万个叶子计算，要 729 秒，也就是 12.15 分钟。香农粗估的十亿次约要 16.7 分钟。差距来自对反复相乘的估计取整。',
  ),
  caveat: t(
    'A fixed cutoff can stop halfway through an exchange. Selectivity can miss a quiet move that wins. Better leaf evaluation, caching repeated positions and sound pruning address different parts of the cost and accuracy problem.',
    '固定截断可能恰好停在交换子力的中间。选择性搜索也会漏掉安静的制胜着。改善叶子估值、缓存重复局面和可靠的剪枝分别处理成本与精度的不同部分。',
  ),
  next: {
    title: 'Deep Blue',
    url: 'https://vision.unipv.it/AI/aa2013-2014/deepblue.pdf',
    guide: 'deep-blue',
    where: t('Deep Blue, Section 2, match search speed', '《深蓝》第 2 节比赛搜索速度'),
    lesson: t(
      'Compare a projected evaluation cost with an observed search throughput. The later system mixes software search and specialized hardware. Positions visited per second and leaf evaluations per second require separate definitions.',
      '把估计的评价成本与实测搜索吞吐量比较。后来的系统结合软件搜索与专用硬件。每秒访问的局面数和每秒评价的叶子数要分别定义。',
    ),
  },
  checks: [
    [
      t(
        'Would doubling throughput buy a complete extra ply here?',
        '吞吐量翻倍够多看一个完整的半回合吗？',
      ),
      t(
        'In the uniform tree one extra ply multiplies the leaves by 30. Doubling speed covers only a small fraction of that new work at the same time budget.',
        '均匀树中多看一个半回合让叶子变成 30 倍。同样时间里，速度翻倍只够承担新增工作的一小部分。',
      ),
    ],
    [
      t('Why evaluate a quiet position after a capture?', '吃子后为什么还要等到局面平静再估值？'),
      t(
        'A recapture may immediately reverse the material gain. Stopping between those moves makes the static score depend on where the cutoff fell.',
        '对方下一步回吃就可能把子力收益逆转。停在这两步之间会让静态分数受截断位置左右。',
      ),
    ],
  ],
  locations: t(
    'Section 2 on p. 4, Sections 6–7 on pp. 12–15, especially the Type A estimate and Type B proposal.',
    '第 4 页第 2 节、第 12–15 页第 6–7 节，重点为 A 型估计和 B 型提案。',
  ),
  model: trace(
    'argument',
    t('Can selective search fit inside a minute?', '选择性搜索能否赶在一分钟内完成？'),
    t('Branches per position', '每局面分支数'),
    t(
      'Hold depth at six plies and evaluate one million leaves each second. Vary the same effective branching factor at every level. This counts leaf work alone.',
      '固定深度为六个半回合，每秒评价一百万个叶子。改变每层相同的有效分支数。只统计叶子工作量。',
    ),
    12,
    [2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 15.0, 18.0, 20.0, 22.0, 25.0, 28.0, 30.0],
    {
      label: t('Leaves after three plies', '三层叶子数'),
      tex: String.raw`@x^3`,
      compute: (x) => x ** 3,
    },
    {
      label: t('Leaves after six plies', '六层叶子数'),
      tex: String.raw`@a^2`,
      compute: (_x, a) => a * a,
    },
    {
      label: t('Evaluation seconds', '评价时间（秒）'),
      tex: String.raw`\frac{@b}{10^6}`,
      compute: (_x, _a, b) => b / 1000000,
    },
  ),
} satisfies Review;
