import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'logical-calculus-ideas-immanent-nervous',
  edition: 'Bull. Math. Biophys. 1943',
  question: t(
    'How can a neuron act like an AND gate and still remember when a signal arrived?',
    '一个神经元怎样实现逻辑与，又保留信号到达的时间关系？',
  ),
  baseline: t(
    'A switchboard lights a lamp only when two switches close together. McCulloch and Pitts idealized a firing event as a proposition that becomes true at a particular time. Once delays are explicit, a network can express whether two events coincide or arrive one tick apart.',
    '接线板上，两个开关同时闭合才能点亮一盏灯。麦卡洛克和皮茨把放电理想化成一个在特定时刻为真的命题。明确延迟后，网络就能表达两件事同时发生，还是相隔一个时刻到来。',
  ),
  mechanism: t(
    'Use equal excitatory contacts E, inhibitory contacts I and a positive threshold θ. Count active excitatory inputs at time t. If the count reaches θ and no inhibitor fires, the cell fires one synaptic delay later. Inhibition is an absolute veto in this idealization. The network structure stays fixed. Timing and wiring do the computation.',
    '取等效的兴奋性接点 E、抑制性接点 I 和正阈值 θ。数时刻 t 活跃的兴奋输入。若达到 θ 且没有抑制输入放电，经过一个突触延迟该单元就放电。在这套理想化里，抑制具有绝对否决权。结构保持固定，由时序和连线完成计算。',
  ),
  formula: String.raw`\begin{aligned}c_t&=\sum_{i\in E}x_i(t)\\y(t+1)&=\mathbf1\{c_t\ge\theta\}\prod_{j\in I}(1-x_j(t))\\y(t+1)&=a(t)\land b(t)\quad(|E|=\theta=2,\ I=\varnothing)\end{aligned}`,
  walk: t(
    'Let a fire only at tick 0 and b only at tick 1. A two-input coincidence cell misses both. Insert one relay on the a path. Its output now meets b at tick 1, and the final cell fires at tick 2. The relay changes which histories count as a match.',
    '设 a 只在时刻 0 放电，b 只在时刻 1 放电。双输入符合单元两次都错过。给 a 的通路加一个中继，它的输出就在时刻 1 和 b 相遇，最后的单元在时刻 2 放电。中继改变了哪些历史会被判为符合。',
  ),
  experiment: t(
    'For a network without cycles, substitute each cell’s logical expression into its successors, moving back one delay per layer. Theorems I and II connect these networks to the paper’s class of temporal expressions in both directions. A positive threshold with no spontaneous activity cannot produce a constant true output from an always silent network.',
    '对没有环的网络，把各单元的逻辑表达式代进后继，每往前一层就回退一个延迟。定理 I 和 II 从两个方向把这类网络和文中规定的时序表达式联系起来。在正阈值且没有自发活动时，始终静默的网络无法凭空产生恒真输出。',
  ),
  comparison: {
    kind: 'example',
    title: t('How selective is a three-input cell?', '三个输入的细胞能筛掉多少情况？'),
    metric: t('Firing patterns among eight binary inputs', '八种二元组合中触发放电的数量'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('θ = 1', 'θ = 1'), 7.0],
      [t('θ = 2', 'θ = 2'), 4.0],
      [t('θ = 3', 'θ = 3'), 1.0],
      [t('θ = 4', 'θ = 4'), 0.0],
    ],
    pair: [0, 3],
    at: t(
      'Three distinct excitatory inputs with one contact each, no inhibitor',
      '三个不同的兴奋输入各接一次，无抑制输入',
    ),
  },
  interpretation: t(
    'Threshold 2 admits the three ways to activate exactly two inputs and the one way to activate all three. Threshold 4 is unreachable. These counts turn into probabilities only after specifying how often each input pattern occurs.',
    '阈值 2 接受恰好两个输入活跃的三种组合和全部活跃的一种组合。阈值 4 无法达到。只有指定每种输入模式的出现频率，计数才能换算成概率。',
  ),
  caveat: t(
    'Feedback requires reasoning over histories. Section III distinguishes a finite recurrent network from one equipped with external tape. The broader computational equivalence is stated there. Logical equivalence alone cannot establish a physiological mechanism for learning.',
    '反馈要求沿历史推理。第 III 节区分有限循环网络和配有外部纸带的网络，并陈述后者更广的计算等价性。逻辑等价本身无法确立学习的生理机制。',
  ),
  next: {
    title:
      'The Perceptron: A Probabilistic Model for Information Storage and Organization in the Brain',
    url: 'https://homepages.math.uic.edu/~lreyzin/papers/rosenblatt58.pdf',
    guide: 'perceptron',
    where: t(
      'The Perceptron, organization of association and response units',
      '《感知机》中联结单元与反应单元的组织',
    ),
    lesson: t(
      'Compare what stays fixed in the two accounts. A hand-wired threshold cell implements a chosen rule. Rosenblatt asks how changes in response strengths can make a system favor one answer after experience.',
      '比较两种理论里什么保持不变。手工连线的阈值单元实现指定规则。罗森布拉特追问反应强度变化怎样让系统在积累经验后偏向一个答案。',
    ),
  },
  checks: [
    [
      t(
        'Can enough excitation overpower a single active inhibitor here?',
        '在这里，足够多的兴奋输入能战胜一个活跃的抑制输入吗？',
      ),
      t(
        'No. The product contains a zero factor. A model that subtracts a finite inhibitory weight would implement a different rule.',
        '不能。乘积里会有零因子。若只减去有限的抑制权重，实行的就是另一条规则。',
      ),
    ],
    [
      t('Does one extra relay leave the same logic intact?', '多一个中继，原来的逻辑还能保留吗？'),
      t(
        'For steady inputs after settling it may. For pulses, delaying only one path changes which events coincide. Track the time indices in the formula.',
        '对稳定后的恒定输入有可能。对脉冲，只推迟一路会改变哪些事件重合。要跟踪公式里的时间下标。',
      ),
    ],
  ],
  locations: t(
    'Five simplifying assumptions on p. 4, Theorems I–II on pp. 6–7, Section III on p. 15.',
    '第 4 页五条简化假设、第 6–7 页定理 I–II、第 15 页第 III 节。',
  ),
  model: trace(
    'proof',
    t('When does inhibition override excitation?', '抑制何时会否决兴奋？'),
    t('Input code', '输入编码'),
    t(
      'Code the active excitatory count from 0 through 3. Add 4 to that code when an inhibitor is on. Compare 3 with 7. Both have all three excitatory contacts active. The threshold is 2.',
      '兴奋输入活跃数用 0 到 3 编码。抑制开启时再加 4。比较 3 和 7，两者的三个兴奋接点都活跃。阈值为 2。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
    {
      label: t('Excitatory count', '兴奋输入数'),
      tex: String.raw`@x\bmod4`,
      compute: (x) => x % 4,
    },
    {
      label: t('Inhibitor state', '抑制状态'),
      tex: String.raw`\lfloor @x/4\rfloor`,
      compute: (x, _a) => Math.floor(x / 4),
    },
    {
      label: t('Next firing bit', '下一时刻放电位'),
      tex: String.raw`\mathbf1[@a\ge2](1-@b)`,
      compute: (_x, a, b) => (a >= 2 ? 1 : 0) * (1 - b),
    },
  ),
} satisfies Review;
