import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'flocks-herds-schools',
  edition: 'SIGGRAPH 1987',
  question: t(
    'How does a flock turn when nobody tells it where to go?',
    '没有谁指挥，鸟群怎样一起转弯？',
  ),
  baseline: t(
    'Animating eighty individual flight paths by hand makes every change of course expensive to edit. Reynolds gave each simulated bird, or boid, its own local view and steering rules. A turn by a few neighbors changes what the next bird perceives.',
    '手工画出八十条飞行路线，改一次方向就要大动干戈。雷诺兹给每只模拟鸟，也就是 boid，配上局部视野和转向规则。几只邻鸟一转弯，下一只鸟看到的情形就变了。',
  ),
  mechanism: t(
    'First avoid a collision, then match nearby velocities, then steer toward the local center. In prioritized allocation, requests r arrive in that order. Start with acceleration budget A. Pay for the magnitude of each accepted request, trim the one that exhausts the budget and ignore later ones. A zero request costs nothing. Vector cancellation does not refund the budget.',
    '先防碰撞，再与邻鸟的速度趋同，最后靠近邻域中心。按优先级分配时，各项请求 r 依次到来。初始加速度额度为 A。每接受一项，就扣掉它的模长。最后一项只能用完余额，后面的请求跳过。零请求不消耗额度。向量相互抵消也不退回额度。',
  ),
  formula: String.raw`\begin{aligned}B_0&=A,\quad c_i=\min(B_{i-1},\|r_i\|)\\B_i&=B_{i-1}-c_i\\a&=\sum_{i:\|r_i\|>0}c_i\,r_i/\|r_i\|\end{aligned}`,
  walk: t(
    'On one axis take budget 5 and requests +4, −3, −2. The first consumes 4. Only 1 of the second fits. Nothing reaches the third. The final acceleration is +3 even though the unrestricted vector sum would be −1.',
    '沿一根轴，额度 5，请求依次为 +4、−3、−2。第一项用去 4，第二项只能接纳 1，第三项没有余额。最终加速度为 +3，直接把全部向量相加则是 −1。',
  ),
  experiment: t(
    'The paper judges split and reunion by watching the animation. On one Lisp machine the simple search made 6,400 comparisons per frame for 80 boids and took about 95 seconds per frame. At that rate 300 frames take about 7.9 hours. Runtime measures cost, while convincing motion remains a visual judgment.',
    '论文通过观看动画判断分群和重聚。单台 Lisp 机用朴素搜索模拟 80 只鸟，每帧做 6,400 次比较，约耗时 95 秒。照这个速度，300 帧约需 7.9 小时。运行时间衡量成本，动作是否逼真仍靠观看判断。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'What does an all-pairs scan cost as the flock grows?',
      '逐对扫描会随鸟群规模增长多少？',
    ),
    metric: t('Comparison slots per frame', '每帧比较槽位'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('20', '20'), 400.0],
      [t('40', '40'), 1600.0],
      [t('80', '80'), 6400.0],
      [t('160', '160'), 25600.0],
    ],
    pair: [0, 3],
    at: t(
      'Population squared, including the diagonal, as in the 80-boid example',
      '沿用 80 只鸟的例子，按数量平方计入对角线',
    ),
  },
  interpretation: t(
    'Doubling the population quadruples the slots checked. A spatial index can skip faraway candidates. Actual speed depends on how crowded each region is and how much it costs to maintain the index.',
    '数量翻倍，要检查的位置增至四倍。空间索引可以跳过远处候选。实际能加速多少，取决于各区拥挤程度和维护索引的开销。',
  ),
  caveat: t(
    'Local rules can produce plausible collective motion without proving that animals follow these rules. A high-priority reaction can still come too late if the view is short or the body cannot turn fast enough.',
    '局部规则可以产生可信的群体运动，却不能证明动物照这些规则行动。若视距短或转弯不够快，即使反应优先级最高也可能来不及。',
  ),
  next: {
    title: 'Graph Attention Networks',
    url: 'https://arxiv.org/pdf/1710.10903v3',
    guide: 'graph-attention-networks',
    where: t(
      'Graph Attention Networks, Section 2, masked neighborhoods',
      '《图注意力网络》第 2 节，邻域掩码',
    ),
    lesson: t(
      'Both approaches limit who can influence one update. Boids allocate physical steering by priority. A graph attention layer learns relative weights for neighbors and combines feature vectors.',
      '两种方法都限制一次更新会受谁影响。模拟鸟按优先级分配转向能力，图注意力层则学习邻居的相对权重来合并特征向量。',
    ),
  },
  checks: [
    [
      t('Why can two nearby flocks stay separate?', '两群鸟相距不远，怎么还能各飞各的？'),
      t(
        'If no bird senses the other group, each local center depends only on its own flock. There is no global center pulling both groups together.',
        '如果没有鸟感知到另一群，局部中心各由本群决定。没有一个全局中心把两群拉到一起。',
      ),
    ],
    [
      t('Why debit magnitudes before summing vectors?', '为什么要先按模长扣账，再把向量相加？'),
      t(
        'Equal and opposite requests have zero net effect but can use up the entire allowance. Counting the net length alone would let later requests through.',
        '大小相等方向相反的请求合起来为零，却可能已用完额度。只看合力的模长会让后续请求挤进来。',
      ),
    ],
  ],
  locations: t(
    'Behavioral rules and prioritized acceleration allocation on pp. 4–5, computing environment on p. 8 and conclusions on p. 9.',
    '第 4–5 页行为规则和优先分配，第 8 页计算环境与第 9 页结论。',
  ),
  model: trace(
    'system',
    t('Which way does this bird turn?', '这只鸟向哪边转？'),
    t('Avoidance request', '避碰请求'),
    t(
      'Use a budget of 5. Avoidance asks for a positive turn. Matching and centering ask for 3 and 2 units in the negative direction. See where the net turn changes sign.',
      '总额度为 5。避碰要求正向转弯，速度匹配和靠拢分别要求反向转 3 和 2 个单位。看看最终转向在哪里改变符号。',
    ),
    5,
    [0.0, 1.0, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0],
    {
      label: t('Accepted avoidance', '接纳的避碰量'),
      tex: String.raw`\min(@x,5)`,
      compute: (x) => Math.min(x, 5),
    },
    {
      label: t('Accepted matching', '接纳的匹配量'),
      tex: String.raw`\min(3,5-@a)`,
      compute: (_x, a) => Math.min(3, 5 - a),
    },
    {
      label: t('Signed acceleration', '带符号加速度'),
      tex: String.raw`@a-@b-\min(2,5-@a-@b)`,
      compute: (_x, a, b) => a - b - Math.min(2, 5 - a - b),
    },
  ),
} satisfies Review;
