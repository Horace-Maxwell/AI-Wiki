import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'mastering-game-go-without-human',
  edition: 'Nature 2017',
  question: t(
    'Where does a self-taught player get a better move to imitate?',
    '没有棋谱老师，棋手从哪儿找到更好的棋可学？',
  ),
  baseline: t(
    'A network can estimate which move looks good now. A search can spend extra computation checking what follows. AlphaGo Zero uses the search’s visit distribution as a richer training target for its own policy. The game’s final outcome supplies a separate target for the value estimate.',
    '网络可以估计眼下哪一步看起来不错。搜索则能多花算力检查后续。AlphaGo Zero 用搜索的访问分布作为自身策略更丰富的学习目标。终局胜负另给价值估计提供目标。',
  ),
  mechanism: t(
    'One residual network maps position s to move probabilities p and value v. Tree search uses both to build visit counts N. Normalize counts with a temperature τ to produce π. Play against a copy, store positions, search distributions and outcomes z from the relevant player’s perspective, then train on the sum of value error, policy cross-entropy and weight decay.',
    '一个残差网络将局面 s 映射到落子概率 p 和价值 v。树搜索使用两者得到访问数 N。用温度 τ 归一化访问数得到 π。与自身副本对弈，存下局面、搜索分布与相应棋手视角的结果 z，再用价值误差、策略交叉熵和权重衰减之和训练。',
  ),
  formula: String.raw`\begin{aligned}(p,v)&=f_\theta(s),\quad\pi_a=\frac{N_a^{1/\tau}}{\sum_bN_b^{1/\tau}}\\\ell&=(z-v)^2-\sum_a\pi_a\log p_a+c\|\theta\|^2\end{aligned}`,
  walk: t(
    'At τ = 1, search counts 75 and 25 give target (0.75,0.25). If the network predicted (0.5,0.5), its policy loss is log 2. For a win with v = 0.4 the value error adds 0.36. The losses train different outputs from the same position.',
    'τ = 1 时，访问数 75 与 25 给出目标 (0.75,0.25)。若网络原预测为 (0.5,0.5)，策略损失是 log 2。若本局获胜且 v = 0.4，价值误差再加 0.36。两项损失从同一局面训练不同输出。',
  ),
  experiment: t(
    'After 72 hours the initial training run defeated AlphaGo Lee 100 games to zero. A separate larger run generated 29 million self-play games over about 40 days. In a 100-game match with two-hour time controls that player defeated AlphaGo Master 89 to 11.',
    '初次训练 72 小时后，以 100 比零击败 AlphaGo Lee。另一次较大规模训练在约 40 天内产生 2,900 万盘自我对弈。在采用两小时用时规则的 100 局比赛中，后者以 89 比 11 战胜 AlphaGo Master。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much did search add in the rating pool?', '在这组排名中，搜索带来多少提升？'),
    metric: t('Reported Elo rating', '论文报告的 Elo 等级分'),
    unit: '',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('Raw network', '裸网络'), 3055.0],
      [t('AlphaGo Lee', 'AlphaGo Lee'), 3739.0],
      [t('AlphaGo Master', 'AlphaGo Master'), 4858.0],
      [t('AlphaGo Zero', 'AlphaGo Zero'), 5185.0],
    ],
    pair: [0, 3],
    at: t(
      'Section 4 on p. 12, internal evaluation pool, raw network without lookahead',
      '第 12 页第 4 节，内部评测池，裸网络不做前瞻',
    ),
  },
  interpretation: t(
    'The searched system is 2,130 Elo points above its raw network in this pool. The difference to Master is 327. Elo is a relative rating derived from game outcomes. A ratio of two ratings has no direct interpretation as playing strength.',
    '在这组对局中，带搜索的系统比裸网络高 2,130 个 Elo 点，领先 Master 327 点。Elo 是由对局结果得到的相对等级分。两个等级分相除不能直接解释为棋力倍数。',
  ),
  caveat: t(
    'The learner has the exact rules, board structure and useful symmetries. No human demonstration is needed for these runs, yet the environment supplies a reliable outcome and valid transitions. A noisy real-world task may lack both.',
    '学习者已知精确规则、棋盘结构和有用的对称性。这些运行无须人类示范，但环境能提供可靠结果与合法转移。带噪的现实任务可能两者都缺。',
  ),
  next: {
    title:
      'A general reinforcement learning algorithm that masters chess, shogi, and Go through self-play',
    url: 'https://discovery.ucl.ac.uk/id/eprint/10069050/1/alphazero_preprint.pdf',
    guide: 'general-reinforcement-learning-algorithm-that',
    where: t(
      'AlphaZero, the policy and value objective on pp. 2–3',
      'AlphaZero 第 2–3 页的策略和价值目标',
    ),
    lesson: t(
      'Move the same search-and-learn cycle to games with draws. A target of zero changes the outcome regression, and symmetries useful for Go may not apply to another board.',
      '把相同的搜索学习循环移到有和局的游戏。零值目标改变结果回归，适合围棋的对称性也未必适合另一张棋盘。',
    ),
  },
  checks: [
    [
      t(
        'Does winning turn every move into a one-hot target?',
        '赢棋后每一步的策略目标都会变成独热向量吗？',
      ),
      t(
        'The outcome supervises the value. The policy follows search visits and can give mass to several moves, including alternatives never played.',
        '结果监督价值。策略跟随搜索访问，可以给多步棋分配质量，包括没真正下出的备选。',
      ),
    ],
    [
      t(
        'Why use a distribution rather than only the winning move?',
        '为何保留分布而不只保留最终走的那一步？',
      ),
      t(
        'A distribution records how strongly the search favored competing options. A single sampled move discards that relative support.',
        '分布记录搜索对各候选支持的强弱。只存抽中的一步会丢掉相对支持度。',
      ),
    ],
  ],
  locations: t(
    'Equation 1 on p. 6, the 72-hour match on p. 8, final training on pp. 10–12 and the search methods.',
    '第 6 页公式 1、第 8 页 72 小时对局、第 10–12 页最终训练与搜索方法。',
  ),
  model: trace(
    'experiment',
    t('How does temperature change a 75-to-25 vote?', '温度怎样改变 75 对 25 的票数？'),
    t('Temperature τ', '温度 τ'),
    t(
      'Fix both visit counts. Vary a positive temperature and normalize the ratio. Small temperatures concentrate play on the most visited action.',
      '固定两项访问数。改变正温度后归一化比例。低温会把落子集中在访问最多的动作上。',
    ),
    5,
    [0.25, 0.4, 0.5, 0.6, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 4.0],
    { label: t('Inverse temperature', '逆温度'), tex: String.raw`1/@x`, compute: (x) => 1 / x },
    { label: t('Visit odds', '访问赔率'), tex: String.raw`3^{@a}`, compute: (_x, a) => 3 ** a },
    {
      label: t('First move share', '首选动作概率'),
      tex: String.raw`\frac{@b}{1+@b}`,
      compute: (_x, _a, b) => b / (1 + b),
    },
  ),
} satisfies Review;
