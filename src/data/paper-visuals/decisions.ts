import { lesson } from '../../lib/paper-picture';

export default {
  'learning-predict-methods-temporal-differences': lesson(
    'temporal',
    [
      'Look from the dashed line at 0.4 toward the target. Left means the old prediction was too high.',
      'The dots mark ten equal steps across the gap. The learning rate allows just the first step.',
      'The new forecast is @c. If the two predictions agree, all the dots coincide and the update vanishes.',
    ],
    [
      '从 0.4 的虚线看向目标。目标在左边，说明原预测偏高。',
      '这些点把间隔分成十等份。按这里的学习率，只走第一小步。',
      '新预测为 @c。如果两次预测一致，所有点就会重叠，更新量为零。',
    ],
  ),
  'simple-statistical-gradient-following-algorithms': lesson(
    'baseline',
    [
      'Compare the gold baseline with the fixed reward of 3. A baseline above the reward makes this sample’s offset negative.',
      'The action was sampled with probability 0.25. For this Bernoulli logit the multiplier is 1 − 0.25.',
      'The lower axis shows the step after multiplying by 0.1. An action-independent baseline can change one step without changing the expected gradient.',
    ],
    [
      '把金色基线同固定奖励 3 比较。基线超过奖励时，这次采样的差值就变为负数。',
      '这次抽到的动作概率为 0.25。对这个伯努利分布的 logit，乘数为 1 − 0.25。',
      '下轴给出再乘以 0.1 后的步长。与所选动作无关的基线可以改变单次更新，同时保持期望梯度不变。',
    ],
  ),
  'finite-time-analysis-multiarmed-bandit': lesson(
    'optimism',
    [
      'Keep time fixed at 100. Doubling the pull count halves the squared exploration bonus.',
      'Take the square root to get the gold width. Four times as many observations halve that width.',
      'Add the fixed blue mean of 0.5. Try 26 and 27 pulls to see the index cross the rival’s mark.',
    ],
    [
      '时间固定为 100。拉动次数翻倍，探索奖励的平方就减半。',
      '开方得到金段的宽度。观测次数变为四倍，金段才会缩短一半。',
      '加上蓝色的固定均值 0.5。试试拉动 26 和 27 次，看看指数怎样越过对手的刻度。',
    ],
  ),
  'bandit-based-monte-carlo-planning': lesson(
    'uct',
    [
      'The child visited 80 times starts at 0.6. Its blue exploration bonus extends the top bar.',
      'With only a quarter as many visits, the lower child gets twice the bonus at the same coefficient.',
      'When the lower bar passes the dashed line, exploration has overcome a 0.2 gap in mean value.',
    ],
    [
      '访问过 80 次的子节点从 0.6 起步，蓝色探索奖励把上条向右延长。',
      '下方节点的访问量只有四分之一。在相同系数下，探索奖励是上方的两倍。',
      '当下条越过虚线时，探索奖励的优势已经抵消了均值上 0.2 的差距。',
    ],
  ),
  'reduction-imitation-learning-structured-prediction': lesson(
    'edgevisits',
    [
      'Blue marks the fraction of visits near the center. Five errors per hundred such visits give @a errors per hundred overall.',
      'Gold marks visits to the edge. Their conditional error is ten times higher, so a short gold segment can matter a lot.',
      'Add both contributions on the lower axis. It counts errors per hundred, on a scale from 0 to 30.',
    ],
    [
      '蓝色表示在中心附近的访问占比。这部分每百次错五次，折算到全部访问中每百次错 @a 次。',
      '金色表示到达边缘的访问。那里的条件错误率是中心的十倍，所以短短的金段也会影响很大。',
      '在下轴把两部分相加。刻度从 0 到 30，表示每百次访问中的错误数。',
    ],
  ),
  'human-level-control-through-deep': lesson(
    'dqn',
    [
      'Follow the larger of the two next-action values. Below 2 the adjustable action has no effect on the maximum.',
      'Discount that maximum by 0.9, then add the immediate reward of 1. The green target is @b.',
      'Compare green with the tick at 3. A target to the right asks the current estimate to rise.',
    ],
    [
      '沿两个后续动作中价值较高的一条走。可调动作的价值低于 2 时，调它不会改变最大值。',
      '先给最大值乘 0.9 的折扣，再加即时奖励 1，得到绿色目标 @b。',
      '把绿点和刻度 3 比较。目标落在右边，表示当前估计需要上调。',
    ],
  ),
  'continuous-control-deep-reinforcement-learning': lesson(
    'actorcritic',
    [
      'Moving the parameter one unit moves the action two units along the horizontal axis.',
      'The gold tangent rises to the left of action 3 and falls to the right. Its slope is zero at the peak.',
      'Multiply the critic’s slope by the actor’s factor of two. The actor gradient is @c for this state.',
    ],
    [
      '参数每变动一个单位，横轴上的动作就变动两个单位。',
      '动作 3 左侧的金色切线向上倾斜，右侧向下，在顶点处斜率为零。',
      '把评价器的斜率乘以策略网络的导数 2。在这个状态下，策略参数的梯度为 @c。',
    ],
  ),
  'mastering-game-go-deep-neural': lesson(
    'rollout',
    [
      'The network keeps the blue portion of the weight. Multiply that portion by the prediction 0.6.',
      'The gold share multiplies a rollout result of −1. With a share of 0.375 the two contributions cancel.',
      'Four visits have already contributed 1.2 in total. A negative new leaf need not make the five-visit mean negative.',
    ],
    [
      '网络保留蓝色部分的权重。用这部分权重乘预测值 0.6。',
      '金色权重乘模拟结果 −1。金色占 0.375 时，两项恰好抵消。',
      '前四次访问已经累计 1.2。新叶节点即使为负，五次访问的平均值也未必为负。',
    ],
  ),
  'deep-reinforcement-learning-human-preferences': lesson(
    'preferencevote',
    [
      'A one-unit increase in A’s score multiplies its odds against B by e. The odds here are @a to one.',
      'A score of zero puts A at the halfway tick because B also scores zero.',
      'The observed vote was for A. A short blue bar therefore produces a large negative log probability.',
    ],
    [
      'A 的分数每增加 1，相对 B 的几率就乘以 e。现在的几率为 @a 比 1。',
      '如果 A 的分数为零，蓝条就到中点，因为 B 的分数也是零。',
      '实际投票选了 A。因此蓝条越短，这一票的负对数概率就越大。',
    ],
  ),
  'mastering-game-go-without-human': lesson(
    'temperature',
    [
      'Temperature one keeps the original ratio. Below one the reciprocal exponent is greater than one.',
      'Raise the visit ratio of three to that exponent. At temperature 0.5 the ratio becomes nine to one.',
      'Normalize the two weights. The lower blue fraction can move far past 75% even though no new search visit occurred.',
    ],
    [
      '温度为 1 时保留原比例。温度低于 1 时，倒数指数大于 1。',
      '把三比一的访问比按该指数乘方。温度为 0.5 时，比例变为九比一。',
      '把两个权重归一化。即使没有增加任何搜索访问，下方蓝色占比也能远超 75%。',
    ],
  ),
  'soft-actor-critic': lesson(
    'softvalue',
    [
      'Gold tracks expected reward. Moving all probability toward the better action raises this straight line.',
      'The entropy bonus alone traces an arch. It reaches the dashed line, ln 2, when the actions are equally likely.',
      'Add the bonus to the gold reward line. The blue curve peaks near 0.731. At 0.99 the extra reward no longer covers the lost entropy.',
    ],
    [
      '金线表示期望奖励。把更多概率分给奖励更高的动作，读数就沿直线上升。',
      '单看熵奖励，曲线像一座拱桥。两个动作等可能时到达金色虚线，峰值为 ln 2。',
      '金色直线表示期望奖励。加上熵奖励之后，蓝色曲线在 0.731 附近达到峰值。试试 0.99，多得的奖励已补不回损失的熵。',
    ],
  ),
  'recurrent-world-models-facilitate-policy': lesson(
    'futures',
    [
      'Divide the fixed logit gap of one by temperature. A larger temperature brings the two scaled logits closer.',
      'The blue share is the probability of choosing the component centered at 2. It approaches half as temperature rises.',
      'The black dot is a weighted mean of the two centers. Sampling can still land close to either center.',
    ],
    [
      '把固定的 logit 差值 1 除以温度。温度越高，缩放后的两项越接近。',
      '蓝色是选中以 2 为中心的分量的概率。升高温度，它会逐渐靠近一半。',
      '黑点是两个中心的加权平均值。真正采样时，结果仍可能落在任意一个中心附近。',
    ],
  ),
  'mastering-atari-go-chess-shogi': lesson(
    'discounted',
    [
      'The first reward arrives immediately. Only the second reward receives one discount in the subtotal.',
      'The green leaf is two steps away. Its multiplier is the discount squared.',
      'At zero discount only the blue reward survives. At one, all three terms reach the root in full.',
    ],
    [
      '第一份奖励立即到账。计算奖励小计时，只有第二份需要打一次折。',
      '绿色叶节点隔着两步，因此乘数是折扣因子的平方。',
      '折扣为零时，只剩蓝色奖励。折扣为 1 时，三项全额传回根节点。',
    ],
  ),
  'general-reinforcement-learning-algorithm-that': lesson(
    'matchpoints',
    [
      'Wins stay at 155. Each new loss replaces a draw, so the gray segment shrinks one game at a time.',
      'The lower bar gives a full point per win and half per draw. Losses add nothing.',
      'The center tick is 500 points. When losses equal wins, the two players split the total equally.',
    ],
    [
      '胜局固定为 155。每增加一次输棋就少一盘和棋，灰段相应缩短。',
      '下条按每胜一盘得一分、每和一盘得半分计算，输棋不得分。',
      '中央刻度代表 500 分。负局数与胜局数相等时，双方平分总分。',
    ],
  ),
};
