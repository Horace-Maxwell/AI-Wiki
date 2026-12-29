import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'mastering-game-go-deep-neural',
  edition: 'Nature 2016',
  question: t(
    'Should a search trust the current board or play the game out?',
    '搜索该相信眼前局面的判断，还是把棋下到底？',
  ),
  baseline: t(
    'A Go position can have hundreds of legal continuations. A policy network suggests plausible moves. A value network estimates the eventual outcome from a position. The 2016 AlphaGo also plays quick simulated games, providing a second signal for positions at the edge of its search.',
    '一个围棋局面可以有数百种合法后续。策略网络提出有希望的落子，价值网络从局面估计最终结果。2016 年的 AlphaGo 还快速模拟整盘棋，为搜索边缘的局面提供另一种信号。',
  ),
  mechanism: t(
    'Learn a policy from expert moves and improve a policy through self-play. Train a value predictor on self-play outcomes. During tree search an edge competes by mean value Q plus an exploration term u informed by a policy prior P. At the leaf mix the value estimate v with rollout result z, then update visited edges using a consistent player perspective.',
    '先从专家棋步学习策略，再用自我对弈改进策略。用自我对弈结果训练价值预测器。树搜索时，各边用平均价值 Q 加上由策略先验 P 引导的探索项 u 竞争。在叶子上混合价值估计 v 与快速模拟结果 z，再按统一的执棋方视角更新经过的边。',
  ),
  formula: String.raw`\begin{aligned}a_t&=\arg\max_a[Q(s_t,a)+u(s_t,a)]\\V(s_L)&=(1-\lambda)v_\theta(s_L)+\lambda z_L\\Q'&=\frac{NQ+V}{N+1}\end{aligned}`,
  walk: t(
    'A leaf estimate of 0.6 and a rollout loss of −1 give −0.2 at λ = 0.5. Suppose an edge previously had four visits averaging 0.3. Adding that leaf value makes its new mean (1.2 − 0.2)/5 = 0.2. One simulated loss need not wipe out earlier evidence.',
    '叶子估计为 0.6，快速模拟输棋为 −1，取 λ = 0.5，混合得 −0.2。某条边先前访问四次，平均 0.3。加入叶子价值，新均值为 (1.2 − 0.2)/5 = 0.2。一次模拟输棋不会抹去全部旧证据。',
  ),
  experiment: t(
    'The single-machine program won 494 of 495 games against other programs. The distributed version won 77% against the single-machine version. In October 2015 the distributed system also played European champion Fan Hui. Extended Data Table 1 records the longer formal games separately from the shorter informal games.',
    '单机版对其他程序 495 局胜 494 局。分布式版对单机版胜率为 77%。2015 年十月，分布式系统还对阵欧洲冠军樊麾。扩展数据表 1 分别记录较长的正式对局与较快的非正式对局。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How many games did AlphaGo win against Fan Hui?',
      '对樊麾的比赛中 AlphaGo 赢了几局？',
    ),
    metric: t('Wins out of five', '五局中的胜局数'),
    unit: '',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('Informal', '非正式'), 3.0],
      [t('Formal', '正式'), 5.0],
    ],
    pair: [0, 1],
    at: t(
      'Extended Data Table 1, five games in each group, different time controls',
      '扩展数据表 1，每组五局，用时规则不同',
    ),
  },
  interpretation: t(
    'The formal result was 5–0. The informal games went 3–2. The two-game difference comes from very small samples with different conditions. It cannot identify an effect of thinking time by itself.',
    '正式赛为 5 比 0。非正式赛为 3 比 2。两局差异来自条件不同的极小样本，不能单独确定思考时间的影响。',
  ),
  caveat: t(
    'The match involved one professional opponent. Training used human examples as well as self-play. Search strength also varies with computing resources. A rollout and a network value may share errors, so blending need not always reduce uncertainty.',
    '这场比赛只涉及一位职业对手。训练既用人类样本也用自我对弈。搜索实力还会随算力而变。快速模拟与网络价值可能有共同误差，混合未必总能减少不确定性。',
  ),
  next: {
    title: 'Mastering the Game of Go without Human Knowledge',
    url: 'https://discovery.ucl.ac.uk/id/eprint/10045895/1/agz_unformatted_nature.pdf',
    guide: 'mastering-game-go-without-human',
    where: t(
      'AlphaGo Zero, the self-play loop and search in Section 2',
      'AlphaGo Zero，第 2 节自我对弈循环与搜索',
    ),
    lesson: t(
      'Trace the source of each teaching signal. The later design learns from search visits and game outcomes, combines policy and value prediction and drops the separate fast rollout evaluation.',
      '追踪各教学信号的来源。后来的设计从搜索访问和棋局结果学习，合并策略与价值预测，去掉独立的快速模拟评估。',
    ),
  },
  checks: [
    [
      t('What remains at λ = 0?', 'λ = 0 时保留什么？'),
      t(
        'Only the network value enters this mixture. The policy prior can still guide which edge is selected.',
        '混合项只剩网络价值。策略先验仍可引导选择哪条边。',
      ),
    ],
    [
      t(
        'Why specify the player’s perspective when backing up a value?',
        '回传价值为什么要交代执棋方视角？',
      ),
      t(
        'One side’s win is the other side’s loss. If each node stores its current player’s value, crossing a turn requires changing sign.',
        '一方赢就是另一方输。若每个节点保存当前执棋方价值，换手时就得变号。',
      ),
    ],
  ],
  locations: t(
    'Figure 3, the leaf evaluation on p. 3, results on p. 5 and Extended Data Table 1 on p. 10.',
    '图 3、第 3 页叶子评估、第 5 页结果与第 10 页扩展数据表 1。',
  ),
  model: trace(
    'experiment',
    t('When does a rollout reverse a positive value?', '快速模拟何时能扭转正价值？'),
    t('Rollout share λ', '模拟占比 λ'),
    t(
      'Use network estimate 0.6 and rollout result −1 from the same perspective. Adjust the rollout share. The final step shows the new mean after four prior visits averaging 0.3.',
      '同一视角下网络估计为 0.6，快速模拟结果为 −1。调整模拟占比。末步给出先前四次均值为 0.3 时的新均值。',
    ),
    6,
    [0.0, 0.1, 0.2, 0.3, 0.375, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Network term', '网络项'),
      tex: String.raw`0.6(1-@x)`,
      compute: (x) => 0.6 * (1 - x),
    },
    { label: t('Leaf value', '叶子价值'), tex: String.raw`@a-@x`, compute: (x, a) => a - x },
    {
      label: t('Updated mean', '更新后均值'),
      tex: String.raw`(1.2+@b)/5`,
      compute: (_x, _a, b) => (1.2 + b) / 5,
    },
  ),
} satisfies Review;
