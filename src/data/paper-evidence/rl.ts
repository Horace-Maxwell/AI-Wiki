import type { EvidenceCheck } from './types';
export default {
  'learning-predict-methods-temporal-differences': {
    claim: {
      en: 'A temporal-difference update can use a later estimate before the final outcome arrives.',
      zh: '时序差分更新可以在最终结果到来之前使用下一时刻的估计。',
    },
    overreach: {
      en: 'Using the later estimate ensures that each update moves toward the true value.',
      zh: '采用下一时刻的估计，保证每一步都更接近真实价值。',
    },
    why: {
      en: 'Set the later forecast too high and compute one update. Part of that error moves backward. Convergence arguments require repeated experience and assumptions beyond one transition.',
      zh: '把下一时刻的预测设得过高，算一次更新。部分误差就会传回来。收敛论证还需要反复的经验和超出单次转移的条件。',
    },
  },
  'q-learning': {
    claim: {
      en: 'The convergence result requires repeated visits to every state–action pair in the stated finite setting.',
      zh: '给定的有限情形下，收敛结论要求反复访问每个状态动作对。',
    },
    overreach: {
      en: 'Taking the largest next action value removes the need for exploration.',
      zh: '更新时取下一步的最大动作价值，就无需探索。',
    },
    why: {
      en: 'Leave an action untried and initialize its value too low. A maximum over stored guesses may keep ignoring it. The visitation condition supplies information that the maximum cannot create.',
      zh: '让一个动作从未被尝试，初值又设得过低。对已有估计取最大值可能一直忽略它。访问条件提供了取最大值本身无法创造的信息。',
    },
  },
  'simple-statistical-gradient-following-algorithms': {
    claim: {
      en: 'A sampled policy update can point against the expected gradient.',
      zh: '一次采样得到的策略更新可能与期望梯度反向。',
    },
    overreach: {
      en: 'An unbiased gradient estimate improves expected reward after every individual update.',
      zh: '梯度估计无偏，就能在每次更新后提高期望奖励。',
    },
    why: {
      en: 'An average direction describes repeated samples at the same parameters. One unlucky reward can send a single step the other way. Large step sizes create another source of error.',
      zh: '平均方向说的是在同一参数下反复采样。一次偶然的奖励可能让单步朝反方向走。步长过大还会另外引入误差。',
    },
  },
  'finite-time-analysis-multiarmed-bandit': {
    claim: {
      en: 'At a fixed time, more observations of an arm reduce its exploration bonus.',
      zh: '在同一时刻，一个选项的观测次数越多，探索奖励越小。',
    },
    overreach: {
      en: 'Once an arm falls behind, its exploration bonus can never increase.',
      zh: '一个选项一旦落后，探索奖励就不可能再增大。',
    },
    why: {
      en: 'Hold its pull count still while the global clock advances. The logarithm of total time grows, so the unused arm’s bonus can increase again.',
      zh: '固定这个选项的尝试次数，让全局时钟继续走。总时间的对数增大，暂时没选的动作就可能重新获得更大的探索奖励。',
    },
  },
  'bandit-based-monte-carlo-planning': {
    claim: {
      en: 'A tree policy can spend its next simulation on an uncertain child.',
      zh: '树策略可能把下一次模拟用在不确定性较高的子节点上。',
    },
    overreach: {
      en: 'The child chosen for one exploratory rollout is the established best move.',
      zh: '被选中做一次探索模拟的子节点就是已经确定的最佳着法。',
    },
    why: {
      en: 'Separate the empirical mean from the exploration bonus. A lower mean can win the next simulation through a large bonus. Choosing what to sample and what to play are distinct decisions.',
      zh: '把经验均值和探索奖励拆开。均值较低的节点可能靠较大的奖励赢得下一次模拟。接下来调查什么和最后下哪一步是两个决定。',
    },
  },
  'reduction-imitation-learning-structured-prediction': {
    claim: {
      en: 'Expert labels on states visited by the learner can help it recover from its own mistakes.',
      zh: '专家给学习器走到的状态加标签，有助于它从自己的错误中恢复。',
    },
    overreach: {
      en: 'Training on learner trajectories removes the need for expert labels.',
      zh: '用学习器自己的轨迹训练就不再需要专家标签。',
    },
    why: {
      en: 'The learner supplies unfamiliar states. An expert still supplies the desired action there. Count how many such judgments are required, especially after a mistake.',
      zh: '学习器带来陌生状态，专家仍要说明在那里应采取什么动作。尤其是出错后，要数清需要多少次这种判断。',
    },
  },
  'human-level-control-through-deep': {
    claim: {
      en: 'A terminal transition removes the continuation term from the target.',
      zh: '终止转移会去掉目标中的后续价值项。',
    },
    overreach: {
      en: 'A strong score across games shows that one trained network transferred to all of them.',
      zh: '多个游戏得分高，说明同一个训练好的网络迁移到了所有游戏。',
    },
    why: {
      en: 'Check which weights were trained for each game. A shared algorithm can train separate players. To demonstrate transfer, evaluate an already trained player on another game under a stated adaptation budget.',
      zh: '核对各个游戏用了哪套训练权重。同一算法可以分别训练多个玩家。要证明迁移，得规定适应预算，把已有玩家带到另一款游戏上测。',
    },
  },
  'continuous-control-deep-reinforcement-learning': {
    claim: {
      en: 'The deterministic actor follows how its critic changes with the action.',
      zh: '确定性策略沿评价网络对动作的变化方向更新。',
    },
    overreach: {
      en: 'A rising critic value guarantees higher return on the real trajectory.',
      zh: '评价网络给出的数值升高，就保证实际轨迹的回报提高。',
    },
    why: {
      en: 'The critic estimates returns from its training experience. The actor may move toward actions rarely represented there. Compare predicted gains with fresh rollouts.',
      zh: '评价网络用已有训练经验估计回报。策略却可能走向几乎没见过的动作。用新试跑检查预测的收益。',
    },
  },
  'mastering-game-go-deep-neural': {
    claim: {
      en: 'The match gives evidence about a complete system against a named opponent.',
      zh: '比赛为整套系统对阵特定对手的表现提供了证据。',
    },
    overreach: {
      en: 'The match score isolates the gain from blending rollouts with a value network.',
      zh: '比赛分数单独测出了混合快速走子与价值网络的收益。',
    },
    why: {
      en: 'Search budget, policy and evaluation all contribute to play. To estimate the contribution of blending, change the blend with the same opponents, positions and budget.',
      zh: '搜索预算、策略和估值都影响下法。要测混合带来的收益，得固定对手、局面和预算，再改变混合比例。',
    },
  },
  'proximal-policy-optimization-algorithms': {
    claim: {
      en: 'Clipping can flatten the objective contribution of one sample.',
      zh: '裁剪可以让一个样本对目标函数的贡献进入平坦区。',
    },
    overreach: {
      en: 'Clipping keeps every probability ratio strictly within the chosen interval.',
      zh: '裁剪强制每个概率比值都落在选定区间内。',
    },
    why: {
      en: 'The objective stops paying for some changes beyond the edge. Other samples still update shared parameters and can move this ratio farther out. Check the ratios after optimization.',
      zh: '越过边界后，目标函数不再奖励某些变化。其他样本仍会更新共享参数，可能把这个比值推得更远。优化后要直接检查比值。',
    },
  },
  'deep-reinforcement-learning-human-preferences': {
    claim: {
      en: 'A learned reward can predict which of two clips a person prefers.',
      zh: '学到的奖励能预测一个人更喜欢两个片段中的哪一个。',
    },
    overreach: {
      en: 'Maximizing the learned reward guarantees the intended behavior on new actions.',
      zh: '最大化学到的奖励，保证新动作也符合人的本意。',
    },
    why: {
      en: 'The policy can discover behavior outside the original comparisons. Ask people to judge those new clips and compare their preferences with the proxy’s ranking.',
      zh: '策略可能发现原比较集之外的行为。让人评价这些新片段，再把人的偏好和代理奖励的排名对照。',
    },
  },
  'mastering-game-go-without-human': {
    claim: {
      en: 'Self-play can supply training outcomes without human game records.',
      zh: '自我对弈可以在没有人类棋谱时提供训练结果。',
    },
    overreach: {
      en: 'Removing human records also removes the need for game rules during training.',
      zh: '去掉人类棋谱也就不再需要训练时的游戏规则。',
    },
    why: {
      en: 'Try playing a game without knowing the legal actions or when it ends. The rules supply transitions and a win signal. The learner still depends on that structure.',
      zh: '试想不知道有哪些合法动作，也不知道何时结束，怎么下一盘棋。规则提供转移和胜负信号，学习器依然依赖这种结构。',
    },
  },
  'soft-actor-critic': {
    claim: {
      en: 'Reward scale changes the balance between return and entropy.',
      zh: '改变奖励尺度，会改变回报和熵之间的平衡。',
    },
    overreach: {
      en: 'Scaling all rewards by a positive constant preserves the optimal stochastic policy at fixed temperature.',
      zh: '固定温度时，给奖励乘一个正常数会保留原来的最优随机策略。',
    },
    why: {
      en: 'Keep the entropy coefficient fixed while enlarging the reward gap. The better action now buys more return for the same loss of entropy. The preferred mixture can change.',
      zh: '固定熵系数，拉大奖励差。同样损失一点熵，现在能换来更多回报。最优混合比例就可能变化。',
    },
  },
  'recurrent-world-models-facilitate-policy': {
    claim: {
      en: 'Simulator randomness can influence how well a learned controller transfers.',
      zh: '模拟器中的随机性会影响学到的控制器迁移得怎样。',
    },
    overreach: {
      en: 'The best virtual score determines the best controller in the original environment.',
      zh: '虚拟环境中分数最高，就确定了原环境里最好的控制器。',
    },
    why: {
      en: 'A policy may exploit a detail the learned world gets wrong. Evaluate the same controllers in the original environment and separate temperature selection from the final test.',
      zh: '策略可能利用学到的世界模型中的某个错误。把同一批控制器放回原环境测试，并把选择温度与最终评测分开。',
    },
  },
  'mastering-atari-go-chess-shogi': {
    claim: {
      en: 'The learned transition can support planning without reconstructing the entire image.',
      zh: '学到的转移可以支持规划，不必重建整幅图像。',
    },
    overreach: {
      en: 'The search uses no legality information from the actual environment.',
      zh: '搜索完全不使用真实环境提供的合法动作信息。',
    },
    why: {
      en: 'Inspect the root and deeper nodes separately. The actual environment masks illegal moves at the root. Deeper predictions rely on the learned model.',
      zh: '把根节点与深层节点分开看。真实环境会在根节点屏蔽非法动作，更深处的预测才依赖学到的模型。',
    },
  },
  'general-reinforcement-learning-algorithm-that': {
    claim: {
      en: 'One training algorithm can produce different networks for several games.',
      zh: '同一训练算法可以为多款游戏分别训练网络。',
    },
    overreach: {
      en: 'The same trained weights played every game in the comparison.',
      zh: '对照中的每款游戏都由同一组训练好的权重来玩。',
    },
    why: {
      en: 'Trace which training run produced each player. Sharing the procedure and using game-specific weights can coexist. A cross-game transfer test would have to reuse the trained parameters.',
      zh: '追踪每个玩家来自哪次训练。共用流程和分别训练权重可以同时成立。跨游戏迁移测试则需要复用已训练参数。',
    },
  },
} satisfies Record<string, EvidenceCheck>;
