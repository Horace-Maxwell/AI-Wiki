import type { EquationNotes } from './types';
export default {
  'learning-predict-methods-temporal-differences': {
    en: [
      'Compare the next forecast with the current one. At the terminal state use the observed outcome z in place of another prediction.',
      'Keep a fraction λ of earlier sensitivities and add the current prediction gradient. The trace remembers which parameters influenced recent forecasts.',
      'Multiply the trace by the signed forecast error and learning rate. At λ = 0 only the current forecast’s gradient remains.',
    ],
    zh: [
      '用下一次预测减当前预测。到达终态时，直接采用观测结果 z 代替下一次预测。',
      '把此前的敏感度保留 λ 这一比例，再加上当前预测梯度。资格迹由此记住哪些参数影响了近期预测。',
      '资格迹乘以带符号的预测误差和学习率。λ 为零时，只剩当前预测的梯度。',
    ],
  },
  'q-learning': {
    en: [
      'Form a target from the reward and discounted best next action value, using zero continuation at a terminal state. Subtract the old estimate and move a fraction α of that gap. The action actually sampled next can differ from the maximizing one.',
    ],
    zh: [
      '奖励加上折扣后的下一状态最大动作价值，形成目标，终态的后续价值取零。目标减旧估计，再沿差值移动 α 这一比例。实际下一步动作可以与取最大值的动作不同。',
    ],
  },
  'simple-statistical-gradient-following-algorithms': {
    en: [
      'Multiply the gradient of the sampled action’s log probability by reward relative to the baseline. Averaging these contributions gives the policy gradient under the stated sampling conditions.',
      'The action probabilities sum to one, whose derivative is zero. This is why subtracting a baseline independent of the sampled action leaves the expected gradient unchanged.',
      'For a binary action, differentiate the Bernoulli log probability through the sigmoid. Sampling one gives 1 − p. Sampling zero gives −p.',
    ],
    zh: [
      '用奖励减基线的差值，乘上采样动作对数概率的梯度。在给定抽样条件下，对这些贡献求期望得到策略梯度。',
      '动作概率之和为一，对它求导得零。因此减去与所采动作无关的基线，不会改变期望梯度。',
      '二元动作的对数概率沿 sigmoid 求导。抽到 1 时导数为 1 − p，抽到 0 时为 −p。',
    ],
  },
  'finite-time-analysis-multiarmed-bandit': {
    en: [
      'Add an uncertainty bonus to the observed mean of an arm already tried. More pulls shrink the bonus at fixed time t.',
      'A suboptimal arm costs its mean gap Δ each time it is chosen in expectation. Multiply by its expected selection count and sum across arms.',
      'For the paper’s bounded stochastic setting, the time-dependent part grows with log T when the positive gaps stay fixed. Smaller gaps enlarge the coefficients.',
    ],
    zh: [
      '一个臂试过之后，在它的观测均值上加探索奖励。固定时刻 t，拉动次数越多，奖励越小。',
      '每选一次次优臂，期望代价等于它与最优臂的均值差 Δ。乘各臂的期望选择次数，再求和。',
      '在文中的有界随机环境下，若正的均值差保持固定，依赖时间的部分按 log T 增长。差距越小，相应系数越大。',
    ],
  },
  'bandit-based-monte-carlo-planning': {
    en: [
      'Try unvisited children first. For a visited child, add an exploration bonus that rises with parent visits N and falls with its own visits n.',
      'The next return G changes the average by its gap from the old average divided by the new count. A heavily visited branch moves less.',
    ],
    zh: [
      '先试尚未访问的子节点。对已访问节点，加上一项随父访问数 N 增长、随自身访问数 n 下降的探索奖励。',
      '新回报 G 与旧均值的差除以新次数，就是均值的改变量。访问次数多的分支受单次回报影响较小。',
    ],
  },
  'reduction-imitation-learning-structured-prediction': {
    en: [
      'At a decision, use the expert with probability β and otherwise the current learner. The mixture changes which states the system visits.',
      'Ask the expert what to do at those visited states, even if the learner chose the action. Add those labels to the accumulated dataset.',
      'Evaluate disagreement under the distribution induced by this round’s policy. A learner that drifts to difficult states can face a very different test.',
    ],
    zh: [
      '每次决策以概率 β 采用专家，否则用当前学习器。这个混合比例会改变系统到达的状态。',
      '对实际到达的状态询问专家应该怎么做，即使当初执行的是学习器的动作。把这些标注并入累计数据。',
      '按本轮策略产生的状态分布衡量分歧。若学习器逐渐进入困难状态，面对的考题就可能大不相同。',
    ],
  },
  'human-level-control-through-deep': {
    en: [
      'Use a separate target network for the best next-action value. A terminal transition sets d to one and removes all continuation value.',
      'Subtract the online network’s prediction for the action taken. A positive error means that prediction falls below the target.',
      'In the simple quadratic example, halving the squared error cancels the two from differentiation. The paper’s error clipping changes large-error updates.',
    ],
    zh: [
      '用独立的目标网络计算下一步最大动作价值。终止转移的 d 为一，后续价值全部消失。',
      '减去在线网络对实际动作的预测值。误差为正，说明当前预测低于目标。',
      '简化算例将误差平方乘二分之一，求导时正好抵消系数二。论文中的误差裁剪会改变大误差时的更新。',
    ],
  },
  'continuous-control-deep-reinforcement-learning': {
    en: [
      'For a continuing transition, the target actor proposes the next action and the target critic scores it. Discount that score and add the observed reward.',
      'First ask how the critic’s value changes with the action. Pass that slope through the actor’s Jacobian to find which parameter changes can raise value.',
      'A small positive τ blends only a fraction of the online parameters into their target copy. This makes the target move more slowly.',
    ],
    zh: [
      '对未终止的转移，目标策略提出下一动作，目标评价器给出分数。分数打折后再加上观测奖励。',
      '先求评价器的价值对动作的导数。再沿策略的雅可比矩阵传回，找出能提高价值的参数变化。',
      '正的 τ 较小时，在线参数只有一小部分混入目标副本，因此目标变化较慢。',
    ],
  },
  'mastering-game-go-deep-neural': {
    en: [
      'During selection, add the exploration term to each move’s current mean. The move with the largest combined score gets this search visit.',
      'Blend a learned estimate of the leaf and the result of a rollout. Both must refer to the same player’s perspective before averaging.',
      'Recover the previous total by multiplying the old average by N. Add one new value and divide by the updated visit count.',
    ],
    zh: [
      '选择阶段给每步棋的当前均值加探索项。合计得分最高的走法获得这次搜索访问。',
      '把模型对叶节点的估计与快速模拟结果混合。两者要先换算到同一方的视角，才能平均。',
      '旧均值乘 N 还原过去的总和。加入一次新价值，再除以更新后的访问数。',
    ],
  },
  'proximal-policy-optimization-algorithms': {
    en: [
      'Compare the ordinary probability-ratio objective with its clipped counterpart and keep the smaller value. For positive advantage the upper cap matters. For negative advantage the lower cap matters because multiplying by a negative reverses the order.',
    ],
    zh: [
      '比较普通概率比目标和裁剪后的目标，取较小值。优势为正时关注上界，优势为负时关注下界，因为乘负数会颠倒大小关系。',
    ],
  },
  'deep-reinforcement-learning-human-preferences': {
    en: [
      'Add the predicted reward at each time in the segment. The resulting scalar scores a whole stretch of behavior.',
      'Normalize two exponentiated segment scores. Only their difference matters, and a tie gives A probability one half.',
      'The preference label q distributes weight across the two possible votes. A confident prediction incurs a large cost if the observed vote goes the other way.',
    ],
    zh: [
      '把片段内每一步的预测奖励加起来，得到整段行为的分数。',
      '对两个片段分数取指数后归一化。概率只取决于分差，打平时 A 的概率为一半。',
      '偏好标签 q 给两种投票结果分配权重。预测越自信，实际投票相反时付出的代价就越大。',
    ],
  },
  'mastering-game-go-without-human': {
    en: [
      'The network proposes moves and estimates value. Search produces visit counts. Raising counts to the reciprocal temperature and normalizing converts them into the policy target π.',
      'The squared term fits the game outcome. The cross-entropy term learns the search policy. The last term penalizes large weights.',
    ],
    zh: [
      '网络给出落子建议和价值估计，搜索得到访问数。把访问数取温度倒数次方再归一化，就得到策略目标 π。',
      '平方项拟合对局结果，交叉熵项学习搜索策略，末项约束过大的权重。',
    ],
  },
  'soft-actor-critic': {
    en: [
      'Average the action value together with a bonus for surprise. In expectation that bonus is α times the policy entropy.',
      'For a continuing transition, add the discounted target state value to the immediate reward. This version learns a separate value network.',
      'Minimize a cost containing the log probability and the negative of the smaller critic estimate. The minimum reduces the influence of overly optimistic values.',
    ],
    zh: [
      '动作价值与意外程度带来的奖励一起求平均。取期望后，这份额外奖励就是策略熵乘 α。',
      '对未终止的转移，在即时奖励上加折扣后的目标状态价值。这个版本单独训练一个价值网络。',
      '最小化的代价包含对数概率项和两位评价器中较小估值的相反数。取较小者能减轻过度乐观估计的影响。',
    ],
  },
  'recurrent-world-models-facilitate-policy': {
    en: [
      'The controller chooses from the current code z and memory h. The model combines that code, memory and chosen action to update the memory.',
      'Predict several possible next codes using a weighted mixture of Gaussian distributions. Each component has its own center and spread.',
      'Weight each component center by its probability to get the overall mean. With separated modes this point can fall between likely futures.',
    ],
    zh: [
      '控制器根据当前编码 z 和记忆 h 选择动作。模型把编码、记忆与所选动作结合，更新记忆。',
      '用加权高斯混合分布预测多种可能的下一编码。每个分量有自己的中心和分散程度。',
      '用各分量的概率给其中心加权，得到总均值。多个峰相隔较远时，均值可能落在几种常见未来之间。',
    ],
  },
  'mastering-atari-go-chess-shogi': {
    en: [
      'Encode the observation history as a root state. Each hypothetical action transforms the previous latent state into a predicted reward and a successor state.',
      'At each successor, read out a prior over possible actions and an estimate of future return. Search can use both without rendering an observation.',
      'For a single-agent path the first reward is undiscounted. Every later reward adds a power of γ, and the leaf value is discounted for all k steps.',
    ],
    zh: [
      '把观测历史编码成根状态。每个假想动作都把旧潜状态转换为预测奖励与后继状态。',
      '在各后继状态读出动作先验与未来回报估计。搜索能直接使用两者，无需渲染观测画面。',
      '在单智能体路径上，首个奖励不打折。之后每个奖励多乘一次 γ，叶节点价值则按全部 k 步打折。',
    ],
  },
  'general-reinforcement-learning-algorithm-that': {
    en: [
      'Train the value prediction on the outcome z and the policy on search frequencies π. The last term discourages large parameter norms.',
      'With outcomes +1, 0 and −1, a draw contributes zero to the signed average. Wins and losses pull in opposite directions.',
      'Add one to that average and halve it. This converts a win to one point, a draw to half a point and a loss to zero.',
    ],
    zh: [
      '价值预测学习结果 z，策略学习搜索频率 π。最后一项限制过大的参数范数。',
      '胜、和、负分别记 +1、0、−1。和棋对带符号的均值贡献为零，胜负向相反方向拉动。',
      '把上述均值加一再减半，就把胜局换成一分、和局换成半分、负局换成零分。',
    ],
  },
} satisfies EquationNotes;
