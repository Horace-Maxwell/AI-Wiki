import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'human-level-control-through-deep',
  edition: 'Nature, 2015',
  question: t(
    'Why train a game player against an older copy of itself?',
    '训练游戏智能体，为什么要留一份旧网络？',
  ),
  baseline: t(
    'Suppose yesterday’s estimate of a good move becomes today’s teaching target. If every update changes both the prediction and the target, the problem can become unstable. A deep Q-network (DQN) separates the network being fitted from the one supplying near-term targets.',
    '假设昨天对好动作的估计成了今天的教学目标。若每次更新同时改变预测和目标，学习可能不稳定。深度 Q 网络（DQN）将正在拟合的网络与暂时提供目标的网络分开。',
  ),
  mechanism: t(
    'Encode recent frames and predict one action value per available discrete action. Store transitions in replay memory and sample them in minibatches to reduce temporal correlation. A periodically copied target network θ⁻ supplies the largest next-state value. A terminal flag d suppresses that term. During one update treat y as fixed.',
    '编码最近的画面，为每个可用离散动作预测价值。将转移存入经验回放，按小批量抽取以减少时间相关性。定期复制的目标网络 θ⁻ 提供下一状态的最大价值。终止标记 d 关闭这一项。一次更新中将 y 看作常数。',
  ),
  formula: String.raw`\begin{aligned}y&=r+\gamma(1-d)\max_{a'}Q_{\theta^-}(s',a')\\\delta&=y-Q_\theta(s,a)\\L_{\rm toy}&=\tfrac12\delta^2\end{aligned}`,
  walk: t(
    'Use reward 1, discount 0.9, next estimates 2 and 4 and current prediction 3. A continuing transition targets 4.6, so δ = 1.6. The same transition ending the episode targets 1, making δ = −2. The example shows squared error before the paper’s error clipping.',
    '取奖励 1、折扣 0.9、下步估计 2 和 4、当前预测 3。若仍继续，目标是 4.6，δ = 1.6。若这步结束回合，目标是 1，δ = −2。例子采用论文误差裁剪前的平方误差。',
  ),
  experiment: t(
    'The Nature study trains separately for each of 49 Atari games with the same architecture and hyperparameter choices. It uses 50 million training frames per game. The reported evaluation runs 30 times for up to five minutes each with varied initial conditions. DQN exceeds the earlier learning methods on 43 games and passes 75% of the human-normalized score on 29.',
    '这篇《自然》研究在 49 个 Atari 游戏上分别训练，共用架构与超参数选择。每个游戏用 5,000 万训练帧。所报评测改变初始条件，运行 30 次，每次最多五分钟。DQN 在 43 个游戏上超过早期学习方法，在 29 个上超过人类归一化分数的 75%。',
  ),
  comparison: {
    kind: 'example',
    title: t('What does ending the episode do to the target?', '回合结束会怎样改变目标？'),
    metric: t('One-step target', '单步目标'),
    unit: '',
    precision: 1,
    direction: 'neutral',
    rows: [
      [t('Terminal', '终止'), 1.0],
      [t('Continuing', '继续'), 4.6],
    ],
    pair: [0, 1],
    at: t(
      'Teaching transition with reward 1, γ = 0.9 and maximum next value 4',
      '教学转移，奖励 1、γ = 0.9、下一最大价值 4',
    ),
  },
  interpretation: t(
    'The continuation adds 3.6. Treating a true terminal state as continuing would import value from outside that episode. A data collection time limit can require a different interpretation from a true terminal condition.',
    '继续项增加 3.6。把真正终止当作继续，会从回合外引入价值。数据采集的时间限制与真正终止可能需要不同处理。',
  ),
  caveat: t(
    'A score above a human reference on some games does not demonstrate one agent transferring among all games. Sparse rewards and long planning horizons remained challenging. A frozen target reduces one instability, without guaranteeing convergence under nonlinear approximation.',
    '在部分游戏超过人类参照不能说明同一个智能体能跨所有游戏迁移。稀疏奖励与长规划时域仍然困难。冻结目标缓解一种不稳定性，却不保证非线性近似下收敛。',
  ),
  next: {
    title: 'Q-learning',
    url: 'https://www.gatsby.ucl.ac.uk/~dayan/papers/cjch.pdf',
    guide: 'q-learning',
    where: t(
      'Q-learning, the tabular update and convergence conditions',
      'Q 学习，表格更新与收敛条件',
    ),
    lesson: t(
      'Replace a single table entry with network outputs that share parameters. Updating one action can now shift values elsewhere. Replay and a delayed target address some of that coupling.',
      '把单个表项换成共享参数的网络输出。更新一个动作就可能改变别处的价值。回放和延迟目标处理一部分耦合。',
    ),
  },
  checks: [
    [
      t(
        'Why not always select the largest predicted action in training?',
        '训练时为何不总选预测值最大的动作？',
      ),
      t(
        'Untried actions may be underestimated. Exploration supplies transitions the current greedy choice would never reveal.',
        '未试动作可能被低估。探索能提供当前贪心选择永远不会揭示的转移。',
      ),
    ],
    [
      t('Does a replay sample automatically have a fresh target?', '回放样本会自动带着新目标吗？'),
      t(
        'The stored item contains the transition. The training rule computes its target using the current target-network snapshot, so the same transition can receive a different target later.',
        '存下的是转移。训练时根据当下目标网络快照计算目标，所以同一转移以后可能得到不同目标。',
      ),
    ],
  ],
  locations: t(
    'Main evaluation on p. 2, Methods on p. 6 and Extended Data Tables 2–3.',
    '第 2 页主要评测、第 6 页方法与扩展数据表 2–3。',
  ),
  model: trace(
    'experiment',
    t('When does the prediction change from too high to too low?', '预测何时从高估变为低估？'),
    t('Second action value', '第二动作价值'),
    t(
      'Use a continuing transition, reward 1, discount 0.9 and current prediction 3. The two next-action values are 2 and x. Inspect the unclipped TD error.',
      '取非终止转移，奖励 1、折扣 0.9、当前预测 3。下步两个动作价值为 2 和 x。观察裁剪前的 TD 误差。',
    ),
    9,
    [-2.0, -1.0, 0.0, 1.0, 2.0, 2.25, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0],
    {
      label: t('Greedy next value', '下步贪心价值'),
      tex: String.raw`\max(2,@x)`,
      compute: (x) => Math.max(2, x),
    },
    { label: t('Target', '目标'), tex: String.raw`1+0.9\cdot @a`, compute: (_x, a) => 1 + 0.9 * a },
    { label: t('TD error', '时间差分误差'), tex: String.raw`@b-3`, compute: (_x, _a, b) => b - 3 },
  ),
} satisfies Review;
