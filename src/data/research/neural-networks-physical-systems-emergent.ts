import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-networks-physical-systems-emergent',
  edition: 'PNAS 1982',
  question: t(
    'Can a damaged memory repair itself one bit at a time?',
    '一段受损的记忆能逐位修复自己吗？',
  ),
  baseline: t(
    'An ordinary address retrieves whatever was stored at that address. Content-addressable memory starts with part of the answer. Hopfield asks whether many simple binary units, each responding to its neighbors, can settle into a stored pattern from a slightly damaged copy.',
    '普通地址能取出该处存好的内容。内容寻址记忆却从答案的一部分出发。霍普菲尔德问，许多只对邻居作出反应的二元单元，能否从轻微受损的副本逐渐回到存过的模式？',
  ),
  mechanism: t(
    'Use states Vᵢ in {0,1}, symmetric couplings T with zero diagonal and fixed thresholds θ. Update one site at a time. Switch it on when net input h is positive and off when negative. Keep ties unchanged. Symmetry makes the two halves of the energy sum agree when one bit changes. A strict change therefore lowers energy.',
    '取状态 Vᵢ 为 0 或 1，连接矩阵 T 对称且对角为零，阈值 θ 固定。每次更新一个位置。净输入 h 为正就开，为负就关，为零则保持。对称性让单个位变化时能量和的两半贡献相等，所以每次严格翻转都降低能量。',
  ),
  formula: String.raw`\begin{aligned}h_i&=\sum_jT_{ij}V_j-\theta_i\\E&=-\tfrac12\sum_{ij}T_{ij}V_iV_j+\sum_i\theta_iV_i\\\Delta E&=-(V_i'-V_i)h_i\le0\end{aligned}`,
  walk: t(
    'Two active neighbors send weights 2 and −0.5 to an inactive site with threshold 1. Its net input is 0.5. Turning it on changes energy by −0.5. There are finitely many binary states, so strict decreases cannot continue forever.',
    '两个开启的邻居向一个关闭的单元分别发送权重 2 和 −0.5，阈值为 1。净输入为 0.5。开启它，能量变化为 −0.5。二元状态只有有限个，严格下降不可能永远继续。',
  ),
  experiment: t(
    'The simulations store five patterns in 30 units. With complementary states counted, the experiment has ten nominal memories. About 85% of random starts reach an assigned memory. When the initial Hamming distance to the nearest memory is at most five, that nearest state is reached more than 90% of the time.',
    '模拟在 30 个单元中存入五个模式。计入互补状态后，实验有十个名义记忆。约 85% 的随机起点到达指定记忆。若初态与最近记忆的汉明距离至多为五，回到该最近状态的比例超过 90%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Where did the random starts settle?', '随机出发会停在哪里？'),
    metric: t('Approximate share of trials', '试验约占比'),
    unit: '%',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Ambiguous', '归属不明'), 5.0],
      [t('Other stable state', '其他稳定态'), 10.0],
      [t('Assigned memory', '指定记忆'), 85.0],
    ],
    pair: [0, 2],
    at: t(
      'Collective behavior study on PDF p. 4, rounded random-start outcomes, N = 30',
      'PDF 第 4 页集体行为研究，随机起点结果取约数，N = 30',
    ),
  },
  interpretation: t(
    'Roughly 15 in 100 trials fall outside the assigned group. The over-90% result conditions on starting close. It uses a different denominator and asks for a particular nearest memory.',
    '每 100 次约有 15 次不属于指定组。超过 90% 的结果限制了起点要近，分母不同，还要求找回特定的最近记忆。',
  ),
  caveat: t(
    'A local minimum can be a spurious memory. Updating all units simultaneously invalidates the single-bit argument. The paper’s estimate near 0.15 patterns per unit comes from small simulations with its storage rule and recall criteria.',
    '局部极小值可能是伪记忆。同时更新所有单元会破坏单个位的论证。每单元约 0.15 个模式的估计来自采用特定存储规则与回忆标准的小型模拟。',
  ),
  next: {
    title: 'Long Short-Term Memory',
    url: 'https://deeplearning.cs.cmu.edu/S23/document/readings/LSTM.pdf',
    guide: 'long-short-term-memory',
    where: t(
      'Long Short-Term Memory, the constant error path and gate design',
      '长短期记忆，恒定误差通路与门设计',
    ),
    lesson: t(
      'Compare a state recovered by settling with a state carried forward while gates control writing and reading. Convergence and retention across a time delay are different tests of memory.',
      '比较通过收敛找回的状态与由门控制写入和读取、沿时间传递的状态。收敛和跨时间间隔保持考验了记忆的不同方面。',
    ),
  },
  checks: [
    [
      t('Why divide the pair sum by two?', '为什么连接对的总和要除以二？'),
      t(
        'For symmetric connections both i to j and j to i occur in the double sum. The factor counts the pair once.',
        '连接对称时，二重和同时出现 i 到 j 与 j 到 i。这个系数让每对只算一次。',
      ),
    ],
    [
      t(
        'If energy stops falling, is the correct pattern guaranteed?',
        '能量不再下降就一定找对模式了吗？',
      ),
      t(
        'Even after every site is stable, the network may have reached an unintended minimum. Check the final bit pattern against stored targets.',
        '即便每个位置都稳定，网络也可能落入意外的极小值。还要把最终位模式与存入的目标核对。',
      ),
    ],
  ],
  locations: t(
    'Equation 7 and the collective behavior simulations on PDF pp. 3–5.',
    '公式 7 及 PDF 第 3–5 页集体行为模拟。',
  ),
  model: trace(
    'experiment',
    t('When will this bit switch on?', '这个位何时开启？'),
    t('Threshold', '阈值'),
    t(
      'Start at zero. Active neighbors supply 1.5 in total. Change the threshold, leave ties alone and update just this bit.',
      '从零开始，开启的邻居总共提供 1.5。调阈值，相等时保持，只更新这一位。',
    ),
    4,
    [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0],
    { label: t('Net input', '净输入'), tex: String.raw`1.5-@x`, compute: (x) => 1.5 - x },
    {
      label: t('New bit', '新状态'),
      tex: String.raw`\mathbf1[@a>0]`,
      compute: (_x, a) => (a > 0 ? 1 : 0),
    },
    {
      label: t('Energy change', '能量变化'),
      tex: String.raw`-@a\cdot @b`,
      compute: (_x, a, b) => -a * b,
    },
  ),
} satisfies Review;
