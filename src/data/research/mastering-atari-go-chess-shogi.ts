import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'mastering-atari-go-chess-shogi',
  edition: 'Nature 2020 · arXiv 1911.08265v2',
  question: t(
    'Can you plan several moves ahead without predicting the next screen?',
    '不预测下一屏像素，也能往后规划几步吗？',
  ),
  baseline: t(
    'A game screen contains details a planner might never need. MuZero asks for a compact internal state that predicts rewards, action preferences and future value. The model can be useful even if its hidden coordinates do not correspond to named objects in the game.',
    '游戏画面里有些细节也许规划永远用不到。MuZero 要求紧凑的内部状态能预测奖励、动作偏好与未来价值。即使隐坐标不对应游戏里有名字的物体，模型仍可能有用。',
  ),
  mechanism: t(
    'Representation h encodes observation history. Dynamics g maps a latent state and hypothetical action to a reward and successor. Prediction f produces a policy prior and a value. Search backs up discounted predicted rewards plus a leaf value. Training unrolls along recorded actions and compares outputs with observed rewards, search policies and value targets.',
    '表示函数 h 编码观测历史。动力学 g 将潜状态与假想动作变成奖励和后继状态。预测函数 f 输出策略先验与价值。搜索回传折扣后的预测奖励及叶子价值。训练沿记录动作展开，用观测奖励、搜索策略和价值目标监督输出。',
  ),
  formula: String.raw`\begin{aligned}s^0&=h(o_{1:t}),\quad (r^k,s^k)=g(s^{k-1},a^k)\\(p^k,v^k)&=f(s^k)\\G^k&=\sum_{j=1}^k\gamma^{j-1}r^j+\gamma^k v^k\end{aligned}`,
  walk: t(
    'For one agent, take two predicted rewards 1 and 2, leaf value 4 and discount 0.9. The backed-up estimate is 1 + 1.8 + 3.24 = 6.04. If the leaf is overestimated by 1, the root estimate rises by 0.81 along this fixed path.',
    '单智能体的两个预测奖励为 1 和 2，叶子价值为 4，折扣取 0.9。回传估计是 1 + 1.8 + 3.24 = 6.04。若叶子高估 1，沿固定路径传回根节点就高估 0.81。',
  ),
  experiment: t(
    'The Atari comparison reports beating R2D2 on 42 of 57 games. A separate experiment uses 200 million environment frames per game and MuZero Reanalyze, which revisits older experience with a newer model. Read the median normalized score in this second setting separately from the number of head-to-head wins.',
    'Atari 比较报告在 57 款游戏中的 42 款超过 R2D2。另一项实验每款游戏使用 2 亿环境帧，采用 MuZero Reanalyze，以较新的模型重新分析旧经验。要把第二个设置的归一化中位分与逐游戏胜出数分开读。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What happened in the 200-million-frame comparison?', '两亿帧比较中结果如何？'),
    metric: t('Human-normalized score, median multiple', '人类归一化分数，倍数中位数'),
    unit: '×',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('IMPALA', 'IMPALA'), 1.92],
      [t('Rainbow', 'Rainbow'), 2.31],
      [t('LASER', 'LASER'), 4.31],
      [t('MuZero Reanalyze', 'MuZero Reanalyze'), 7.31],
    ],
    pair: [0, 3],
    at: t(
      'Section 4, p. 5, 57 Atari games. Reported percentages divided by 100, human reference = 1.',
      '第 4 节第 5 页，57 款 Atari 游戏。原文百分数除以 100，人类参照为 1。',
    ),
  },
  interpretation: t(
    'The two highest medians differ by 300 percentage points of normalized score. A median of 731% does not imply every game beats the reference. It is a score ratio relative to random and human performance, not an accuracy.',
    '最高两个中位数相差 300 个归一化分数百分点。中位数 731% 不代表每款游戏都超过参照。这是相对随机和人类表现的分数比，并非准确率。',
  ),
  caveat: t(
    'Appendix A states that legal actions are masked at the root from the actual environment. Deeper search relies on the learned model. This deterministic latent transition does not explicitly branch over random outcomes. Model errors can compound with depth.',
    '附录 A 说明根节点按真实环境屏蔽非法动作。更深搜索依靠学习到的模型。这个确定性潜转移没有对随机结果显式分叉。模型误差可能随深度累积。',
  ),
  next: {
    title:
      'A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play',
    url: 'https://discovery.ucl.ac.uk/id/eprint/10069050/1/alphazero_preprint.pdf',
    guide: 'general-reinforcement-learning-algorithm-that',
    where: t(
      'AlphaZero, search using exact game rules on pp. 2–3',
      'AlphaZero 第 2–3 页基于精确规则的搜索',
    ),
    lesson: t(
      'Follow the successor of one imagined move. AlphaZero computes it with known rules. MuZero learns a state transition and reward for the same planning interface. Only the real root requires an observed position here.',
      '跟踪一手假想棋的后继。AlphaZero 由已知规则计算，MuZero 为相同规划接口学习状态转移与奖励。这里只有实际根节点需要观测局面。',
    ),
  },
  checks: [
    [
      t('If a latent state cannot redraw the board, is it useless?', '潜状态画不回棋盘就没用吗？'),
      t(
        'It may still preserve the information needed to plan. Test reward, policy and value predictions along relevant continuations.',
        '它仍可能保留规划所需的信息。要沿相关后续检查奖励、策略和价值预测。',
      ),
    ],
    [
      t('Why might a deeper search make the estimate worse?', '为什么更深搜索可能让估计变差？'),
      t(
        'A learned transition can drift into poorly modeled states. Additional steps can accumulate reward errors or expose misleading high values.',
        '学习转移可能漂到建模不准的状态。多走几步可能累积奖励误差或遇到误导性的高价值。',
      ),
    ],
  ],
  locations: t(
    'Figure 1 on p. 3, Section 4 on p. 5, Appendix A on p. 11 and Appendix H.',
    '第 3 页图 1、第 5 页第 4 节、第 11 页附录 A 及附录 H。',
  ),
  model: trace(
    'experiment',
    t('How much of a distant value reaches the root?', '远端价值能传回根节点多少？'),
    t('Discount γ', '折扣 γ'),
    t(
      'Use predicted rewards 1 and 2 followed by a leaf of value 4. Change only the discount γ. Track a fixed single-agent path.',
      '预测奖励依次为 1 与 2，叶子价值为 4。固定单智能体路径，只改变折扣 γ。',
    ),
    9,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0],
    {
      label: t('Reward subtotal', '奖励小计'),
      tex: String.raw`1+2\cdot @x`,
      compute: (x) => 1 + 2 * x,
    },
    {
      label: t('Leaf contribution', '叶子贡献'),
      tex: String.raw`4\cdot @x^2`,
      compute: (x, _a) => 4 * x ** 2,
    },
    {
      label: t('Root estimate', '根节点估计'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
