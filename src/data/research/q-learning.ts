import { t, type Review } from './review';

export default {
  id: 'q-learning',
  edition: 'Machine Learning 8 · 279–292',
  fullText: 'https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf',
  question: t(
    'How can a move with no reward turn into the best move?',
    '眼前一分都拿不到的一步，怎么会成为最佳选择？',
  ),
  baseline: t(
    'At a fork, left pays 1 and ends the game. Right pays 0 but opens a room with a prize worth 4. You know neither the map nor the prizes. Each visit reveals just a reward and where you went. A greedy rule based only on today’s reward would miss the room.',
    '岔路口往左拿 1 分，游戏结束。往右眼前得 0 分，却能走到藏着 4 分奖品的房间。你事先既没地图，也不知道奖品在哪。每一步只看到所得和落脚点。若只看眼前得分，就会错过房间。',
  ),
  mechanism: t(
    'Keep one entry Q(s,a) for each state and action. After moving to s′ with reward r, estimate the rest by taking the best entry in that next row, discounted by γ. At a terminal state the rest is zero. The step size α controls how far to move toward that target. Your next actual move may still be exploratory.',
    '每个状态和动作在表里占一格 Q(s,a)。走到 s′ 拿到 r 后，用下一行的最大值估计后续收益，再乘折扣 γ。若已经终止，后续收益为零。步长 α 决定朝这个目标走多远。下一步实际行动仍可以探索别的方向。',
  ),
  formula: String.raw`Q(s,a)\gets Q(s,a)+\alpha\big[r+\gamma\max_b Q(s',b)-Q(s,a)\big]`,
  walk: t(
    'Start at zero with γ = 0.9 and α = 0.5. On visit one, moving right still has target zero. Collecting the prize changes its own entry to 2. On visit two, moving right sees that 2 and rises to 0.9. The prize entry then rises to 3. On visit three, right moves halfway from 0.9 toward 2.7, reaching 1.8.',
    '初值全零，取 γ = 0.9、α = 0.5。第一趟往右的目标仍是零。拿奖后，领奖那格变成 2。第二趟往右时已经能看到这个 2，往右那格涨到 0.9。随后领奖那格涨到 3。第三趟往右，从 0.9 朝 2.7 走一半，到达 1.8。',
  ),
  experiment: t(
    'Watkins and Dayan give a proof. The chart is a hand calculation for a two-step deterministic game. In the paper’s proof an artificial replay process uses old transitions and step sizes. Its optimal values match the current table, which lets the authors connect a stream of random updates to a sequence of decision problems.',
    'Watkins 和 Dayan 给出的是证明。图里是我们对一个确定性两步游戏的手算。论文构造了一个人造的动作回放过程，使用以往的转移和步长。它的最优价值对应当前表格，作者借此把一串随机更新转成一系列决策问题。',
  ),
  comparison: {
    kind: 'example',
    title: t('Watch the prize travel back one move', '看奖品怎样影响前一步'),
    metric: t('Value of turning right', '往右的估计价值'),
    unit: '',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('Visit 1', '第 1 趟'), 0],
      [t('Visit 2', '第 2 趟'), 0.9],
      [t('Visit 3', '第 3 趟'), 1.8],
      [t('Optimal value', '最优值'), 3.6],
    ],
    pair: [1, 2],
    at: t(
      'Original example. Always go right, then collect 4. Update in travel order. The last row is the exact discounted prize 0.9 × 4, not another visit.',
      '本站算例。每次都往右再取 4 分，按行动顺序更新。末行为折扣后的准确价值 0.9 × 4，另列作对照。',
    ),
  },
  interpretation: t(
    'Only the entry you update changes. The first move needs another visit to learn about a later reward. After three visits its estimate exceeds the known payoff of 1 on the left. None of this requires the agent to predict a map.',
    '每次只改正在更新的格子。要让前一步知道后面有奖，得重新走到它。到第三趟，往右的估计已高于题设里往左的 1 分。整个过程无需预测地图。',
  ),
  caveat: t(
    'The discounted theorem concerns a finite stationary Markov setting with bounded rewards. For every state-action pair, keep visiting, with step sizes whose sum diverges and whose squared sum stays finite. Then the table converges almost surely. The constant step and right-only visits in our illustration do not meet these conditions. The proof gives no deadline for success or guarantee for a neural network.',
    '折扣情形的定理研究有限、平稳、奖励有界的马尔可夫环境。每个状态动作对都要反复访问，各自步长之和发散、平方和有限，才能据此得到表格几乎必然收敛的结论。算例里固定步长、只往右走，没满足这些条件。证明也没有给出成功期限，或为神经网络提供保证。',
  ),
  next: {
    title: 'Double Q-learning',
    url: 'https://papers.nips.cc/paper_files/paper/2010/file/091d584fced301b442654dd8c23b3fc9-Paper.pdf',
    where: t('van Hasselt, 2010, Algorithm 1', 'van Hasselt，2010 年，算法 1'),
    lesson: t(
      'The largest noisy estimate can win by luck. Use one table to select the next action and another to value it. This can reduce optimism but can also underestimate the maximum.',
      '带噪估计可能靠运气夺冠。用一张表选下个动作，再用另一张表估值，能减轻乐观偏差，也可能低估最大值。',
    ),
  },
  checks: [
    [
      t(
        'At what discount do the two routes tie in true value?',
        '折扣取多少时，两条路线真实价值相同？',
      ),
      t(
        'Left is worth 1 and right is worth 4γ. They tie at γ = 0.25. The delay matters even when the prize is certain.',
        '左边值 1，右边值 4γ。γ = 0.25 时打平。即使确定能拿奖，等待也会影响选择。',
      ),
    ],
    [
      t(
        'Does 1 divided by the visit count satisfy the step-size sums?',
        '用访问次数的倒数作步长，能满足两项求和条件吗？',
      ),
      t(
        'Yes. For each pair visited infinitely often the harmonic sum diverges and the sum of inverse squares converges. A global counter can shrink too fast for a rarely visited pair.',
        '能。对每个被无限次访问的状态动作对，调和级数发散，平方倒数之和收敛。换成全局计数器，少见的组合可能降得太快。',
      ),
    ],
  ],
  locations: t(
    '§2 and the theorem on printed page 282 for the update and conditions. §3 for the action-replay construction. §4 discusses a separate absorbing, undiscounted case.',
    '第 2 节及印刷页 282 的定理说明更新和条件。第 3 节构造动作回放过程。第 4 节另谈有吸收状态的无折扣情况。',
  ),
} satisfies Review;
