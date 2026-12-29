import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'learning-predict-methods-temporal-differences': {
    a: 0.2,
    b: 0.6,
    prompt: {
      en: 'An early forecast is still 0.4. A later observation now looks more promising. How does the update revise the early forecast?',
      zh: '先前的预测仍是 0.4。后来看到的情况更乐观了，更新后的早期预测怎样变？',
    },
    why: {
      en: 'The next forecast moves from below the old estimate to above it. The correction changes sign. With a learning rate of one tenth, the revised estimate moves only a tenth as far as the next forecast.',
      zh: '后续预测从低于旧估计变成高于它，修正量随之变号。学习率为十分之一，更新后估计的变化幅度也只有后续预测变化幅度的十分之一。',
    },
  },
  'q-learning': {
    a: 0.5,
    b: 1,
    prompt: {
      en: 'A move looks better after you see where it leads. Trust the new target completely instead of meeting it halfway. What happens to the action value?',
      zh: '看到下一状态后，这步棋看起来更好了。从只信新目标一半改为全信，这个动作的价值怎样变？',
    },
    why: {
      en: 'The old estimate is 2 and the target is 4.6. A half step keeps half of the old estimate. A full step closes the entire gap on this update.',
      zh: '旧估计为 2，目标为 4.6。走半步会保留一半旧估计，走满一步就把本次差距全部补上。',
    },
  },
  'simple-statistical-gradient-following-algorithms': {
    a: 2,
    b: 4,
    prompt: {
      en: 'The sampled action earned three. Raise the baseline past that reward. What happens to the update of the action’s logit?',
      zh: '采样动作得了三分。把基线提高到超过这份奖励，动作的 logit 更新量怎样变？',
    },
    why: {
      en: 'Subtracting the baseline changes the centered reward from positive to negative. The learning rate and the derivative are positive, so the step changes sign too. This describes one draw.',
      zh: '减去基线后，中心化奖励由正变负。学习率和导数都为正，因此更新量也变号。这里说的是一次采样。',
    },
  },
  'finite-time-analysis-multiarmed-bandit': {
    a: 26,
    b: 27,
    prompt: {
      en: 'Compare two histories at the same time with the same average reward. One contains a single extra pull of this arm. How does its upper bound change?',
      zh: '比较同一时刻、平均奖励相同的两段历史。其中一段多拉了这个拉杆一次，它的置信上界怎样变？',
    },
    why: {
      en: 'The visit count sits under the square root in the denominator. A small reduction in the exploration bonus takes the index from just above the rival’s 1.092 to just below it.',
      zh: '访问次数在根号内作分母。探索奖励只少了一点，指数就从略高于对手的 1.092 变成略低于它。',
    },
  },
  'bandit-based-monte-carlo-planning': {
    a: 0.8,
    b: 0.85,
    prompt: {
      en: 'A rarely visited child has a weaker mean. Give exploration slightly more weight. How does this child’s margin over the familiar one change?',
      zh: '较少访问的子节点均值偏低。稍微加大探索权重，它相对熟悉节点的分差怎样变？',
    },
    why: {
      en: 'The rare child has a quarter of the visits, so its bonus grows twice as fast. Across these settings the extra bonus just overtakes the gap in means.',
      zh: '少见节点的访问次数只有对方的四分之一，奖励项的增长速度却是对方的两倍。在这两个设置之间，多出的探索奖励刚好超过了均值差。',
    },
  },
  'reduction-imitation-learning-structured-prediction': {
    a: 0.05,
    b: 0.2,
    prompt: {
      en: 'A driver makes the same fraction of mistakes near the edge as before, and the same in the center. More trips now reach the edge. What happens to overall error?',
      zh: '驾驶员在边缘和中央各自的犯错率都没变。现在更多行程会走到边缘，总错误率怎样变？',
    },
    why: {
      en: 'At the edge, mistakes occur ten times as often as in the center. Giving that group more weight raises the combined error even though each conditional error stayed fixed.',
      zh: '边缘的犯错率是中央的十倍。即使各处的条件错误率不变，给边缘更大的权重也会推高总体错误率。',
    },
  },
  'human-level-control-through-deep': {
    a: -1,
    b: 2,
    prompt: {
      en: 'A weak next action catches up with the best action but never beats it. What happens to the current transition’s TD error?',
      zh: '下一步的弱动作追平了最佳动作，却始终没超过它。当前转移的时序差分误差怎样变？',
    },
    why: {
      en: 'The maximum next value is 2 throughout. The target stays at 1 + 0.9 × 2, and the current prediction stays at 3. Adding another way to tie the maximum leaves the error unchanged.',
      zh: '下一步的最大价值始终为 2。目标维持在 1 + 0.9 × 2，当前预测仍是 3。多一个并列最佳的动作，误差并不变。',
    },
  },
  'continuous-control-deep-reinforcement-learning': {
    a: 1,
    b: 2,
    prompt: {
      en: 'The actor sends twice its parameter to the critic. Move the chosen action across the critic’s peak at three. How does the actor gradient change?',
      zh: '演员把参数的两倍作为动作交给评论家。让动作越过评论家曲线在动作值为三时的峰顶，演员梯度怎样变？',
    },
    why: {
      en: 'The critic slopes up at action two and down at action four. The actor’s derivative multiplies each slope by two, preserving its sign. The gradient now points back toward the peak.',
      zh: '动作取二时评论家曲线向上，取四时向下。演员的导数把两处斜率都乘以二，保留原来的符号。新的梯度指回峰顶。',
    },
  },
  'mastering-game-go-deep-neural': {
    a: 0.1,
    b: 0.5,
    prompt: {
      en: 'The network likes a move, but a simulated game ends in defeat. Give the simulation more weight. Where does the five-visit mean go?',
      zh: '网络看好这步棋，模拟对局却输了。提高模拟结果的权重，五次访问的均值往哪边走？',
    },
    why: {
      en: 'The new evaluation moves toward a loss. The previous four visits still contribute the same sum. Dividing by five softens the change in the mean.',
      zh: '这次评估更偏向负分。前四次访问的总分固定，最后除以五，均值的变化幅度就小了。',
    },
  },
  'proximal-policy-optimization-algorithms': {
    a: 1.25,
    b: 1.7,
    prompt: {
      en: 'The sampled action has positive advantage. Its probability ratio is already past the upper clip. What happens to this term of the objective if the ratio grows again?',
      zh: '采样动作的优势为正，概率比已经越过裁剪上界。比值继续增加，目标函数里的这一项怎样变？',
    },
    why: {
      en: 'The clipped term stays at 1.2 while the raw term grows. The objective takes the smaller one. This single sample gives no additional reward for pushing farther.',
      zh: '裁剪项停在 1.2，原始项继续上升。目标取两者中较小的那个。这一个样本不会为继续推高比值提供额外奖励。',
    },
  },
  'deep-reinforcement-learning-human-preferences': {
    a: -1,
    b: 1,
    prompt: {
      en: 'A human chose clip A. Shift the model from favoring B to favoring A. How does the loss for this vote change?',
      zh: '人选了片段 A。模型从偏好 B 变成偏好 A，这一票的损失怎样变？',
    },
    why: {
      en: 'The model now gives the observed vote a higher probability. Its negative log therefore falls. The gap between the scores is what the comparison uses.',
      zh: '模型现在给实际投票分配了更高概率，取负对数后损失就下降。比较时起作用的是两个片段的分差。',
    },
  },
  'mastering-game-go-without-human': {
    a: 1,
    b: 0.5,
    prompt: {
      en: 'Search visited the first move three times as often as the second. Cool the move selection rule. How does the first move’s share change?',
      zh: '两个候选走法中，前者的搜索访问次数是后者的三倍。调低选棋温度，前者的入选概率怎样变？',
    },
    why: {
      en: 'Halving the temperature from one squares the visit ratio. Three to one becomes nine to one. Normalizing gives the favorite a larger share.',
      zh: '温度从一减半，访问次数之比就要取平方。入选概率之比从三比一变成九比一，归一化后，热门走法占比更高。',
    },
  },
  'soft-actor-critic': {
    a: 0.7,
    b: 0.9,
    prompt: {
      en: 'Choose the better-paying action even more often. If the objective also rewards variety, how does the total soft value change here?',
      zh: '更频繁地选择回报较高的动作。如果目标还奖励多样性，例子里的软价值总和怎样变？',
    },
    why: {
      en: 'Expected reward rises by 0.2. Entropy falls from about 0.61 to 0.33. With unit weight on entropy, the loss of variety outweighs the extra reward.',
      zh: '期望奖励增加 0.2，熵却从约 0.61 降到 0.33。熵的权重为一，损失的多样性超过了多赚的奖励。',
    },
  },
  'recurrent-world-models-facilitate-policy': {
    a: 0.5,
    b: 2,
    prompt: {
      en: 'Two possible futures sit at opposite ends of a line. The positive one is favored. Raise the mixing temperature. Which way does their mean move?',
      zh: '两种未来分布在直线两端，正向的那个更占优势。调高混合温度，均值往哪边走？',
    },
    why: {
      en: 'A higher temperature shrinks the gap between the scaled logits. More mass shifts toward the negative component. The mean approaches zero even though neither component center moves.',
      zh: '温度越高，缩放后的分数越接近，负向分量分到的概率就越多。两个分量的中心都没动，均值却向零靠近。',
    },
  },
  'mastering-atari-go-chess-shogi': {
    a: 0.5,
    b: 1,
    prompt: {
      en: 'The reward at every stop is positive. Let later rewards count in full. How does that change the value backed up to the root?',
      zh: '沿途每笔奖励都为正。让未来奖励全额计入，回传到根节点的价值怎样变？',
    },
    why: {
      en: 'The immediate reward already counts in full. The next reward loses one factor of discount, the leaf loses two. The distant leaf accounts for three of the four points gained.',
      zh: '即时奖励本来就全额计入。下一笔奖励去掉一重折扣，叶节点去掉两重。总共增加四分，其中三分来自远处的叶节点。',
    },
  },
  'general-reinforcement-learning-algorithm-that': {
    a: 150,
    b: 160,
    prompt: {
      en: 'Keep the win count and match length fixed. Turn ten draws into losses. How does the match score move?',
      zh: '胜局数和总局数固定，把十场和棋改成输棋。比赛得分率怎样变？',
    },
    why: {
      en: 'Each converted draw costs half a point. Five points across a thousand games cost half a percentage point. The score crosses below the halfway mark despite the identical win count.',
      zh: '每场改判的和棋损失半分。千局少五分，得分率少半个百分点。赢的局数没变，得分率却从过半变成了不到一半。',
    },
  },
} satisfies Record<string, PredictionPrompt>;
