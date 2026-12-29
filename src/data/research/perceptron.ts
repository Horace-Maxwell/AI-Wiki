import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'perceptron',
  edition: 'Psychological Review, 1958',
  question: t(
    'Could seven yes-or-no answers distinguish a hundred patterns?',
    '七个是非问题能分清一百种图案吗？',
  ),
  baseline: t(
    'Imagine labeling each of a hundred shapes with its own lamp. A second design uses pairs of lamps, one pair for each binary property. Rosenblatt’s question is how sensory inputs can acquire useful associations and activate an appropriate response. Counting lamp patterns is the easy part. Learning stable properties is harder.',
    '想象给一百种形状各配一盏灯。另一种设计是把灯配对，每对表示一种二元属性。罗森布拉特关心的是感官输入怎样形成有用的联结，激活合适的反应。数出灯的组合很容易，学到稳定属性则更难。',
  ),
  mechanism: t(
    'In a simplified reading of the architecture, sensory activity excites association units. Their active pattern a contributes to competing responses through modifiable strengths v. Experience changes which response a pattern favors. Separately, if each of m response pairs carries one independent binary choice, there are at most 2 to the power m distinct codes. The sum below sketches a response drive.',
    '按简化的架构理解，感觉活动激发联结单元。它们的活跃模式 a 通过可变强度 v 影响相互竞争的反应。经验改变模式偏向哪种反应。另看编码，若 m 对反应单元各自承载一次独立二选一，最多有 2 的 m 次方种不同编码。下式求和示意反应驱动力。',
  ),
  formula: String.raw`\begin{aligned}s_j&=\sum_i v_{ij}a_i\\N&\le2^m\\m_{\rm min}&=\lceil\log_2N\rceil\quad(N\ge2)\end{aligned}`,
  walk: t(
    'Six pairs permit 64 patterns. Seven permit 128. Label 100 classes with different seven-bit words and 28 words remain spare. If two bits always agree, only six choices remain free and the same seven pairs can express at most 64 patterns.',
    '六对允许 64 种模式，七对允许 128 种。若用不同的七位串标记 100 类，就余下 28 种编码。若两位始终一致，只有六个自由选择，同样七对就至多表示 64 种。',
  ),
  experiment: t(
    'The paper makes the seven-pair comparison conditional on ideal binary characteristics. Its later discussion describes simulations of spontaneous organization under particular changes in association values. The counting argument alone supplies neither a learning curve nor a prediction about recognition on unseen shapes.',
    '论文以存在理想二元特征为前提讨论七对单元。稍后又描述在联结值按特定方式变化时出现自发组织的模拟。单凭计数既得不到学习曲线，也预测不了新形状的识别表现。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'How many distinct codes can the response pairs carry?',
      '反应单元对最多能承载多少种编码？',
    ),
    metric: t('Maximum distinct binary codes', '最多不同二元编码数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('4 pairs', '4 对'), 16.0],
      [t('5 pairs', '5 对'), 32.0],
      [t('6 pairs', '6 对'), 64.0],
      [t('7 pairs', '7 对'), 128.0],
      [t('8 pairs', '8 对'), 256.0],
    ],
    pair: [0, 4],
    at: t(
      'One binary choice per pair, every combination available',
      '每对二选一，假设所有组合都可用',
    ),
  },
  interpretation: t(
    'One extra independent bit doubles capacity. A redundant bit may add no new codes. Capacity counts addresses. It leaves open how well noisy examples of the same class map to one address.',
    '多一个独立位，容量翻倍。多一个冗余位可能一个新编码也没增加。容量数的是地址，还没有回答带噪声的同类样例能否稳定落在同一地址。',
  ),
  caveat: t(
    'A representation that detects shapes can still struggle with a relation such as which object lies to the left of another. The original architecture and probability arguments cover more than the single linear update commonly taught under the name perceptron.',
    '能检出形状的表示仍可能难以表达哪个物体在另一个左边这样的关系。原文的架构和概率论证比今天常用感知机之名讲授的单个线性更新更广。',
  ),
  next: {
    title: 'A Logical Calculus of the Ideas Immanent in Nervous Activity',
    url: 'https://home.csulb.edu/~cwallis/382/readings/482/mccolloch.logical.calculus.ideas.1943.pdf',
    guide: 'logical-calculus-ideas-immanent-nervous',
    where: t('A Logical Calculus, assumptions on p. 4', '《神经活动的逻辑演算》第 4 页假设'),
    lesson: t(
      'In the earlier model a chosen wiring implements a logical relation. Rosenblatt shifts attention to how experience can change response preferences given an initially organized network.',
      '早期模型以指定连线实现逻辑关系。罗森布拉特把注意力移到有了初始组织后，经验怎样改变反应偏好。',
    ),
  },
  checks: [
    [
      t(
        'Do 128 possible codes imply 128 reliably recognized classes?',
        '128 个可能编码就意味着能可靠识别 128 类吗？',
      ),
      t(
        'No. A class may occupy several codes or share one with another class. Recognition depends on the representation and the noise in the input.',
        '不能。一类可能占用多个编码，也可能和另一类共用同一编码。识别取决于表示和输入噪声。',
      ),
    ],
    [
      t(
        'Why does the minimum jump between 128 and 129 classes?',
        '为何从 128 类到 129 类时最低位数突增？',
      ),
      t(
        'Seven bits use every available word at 128. One further distinct label needs another bit, which opens 256 possible words.',
        '128 类时七位的每种编码都已用完。再添一个不同标签就需要多一位，可用编码随之变成 256 种。',
      ),
    ],
  ],
  locations: t(
    'Organization on pp. 4–5, binary coding on p. 17, spontaneous organization and limitations on pp. 19–20.',
    '第 4–5 页组织方式、第 17 页二元编码、第 19–20 页自发组织与局限。',
  ),
  model: trace(
    'argument',
    t('Where does another bit become necessary?', '何处必须多用一位？'),
    t('Number of classes', '类别数'),
    t(
      'Choose a class count. Assign distinct fixed-length binary words, with every word available and no allowance for error correction. Check the steps around powers of two.',
      '选择类别数。用定长二元串分别标记，允许用全部编码，不留纠错冗余。留意二的幂附近的跳变。',
    ),
    12,
    [
      2.0, 3.0, 4.0, 5.0, 8.0, 9.0, 16.0, 17.0, 32.0, 33.0, 64.0, 65.0, 100.0, 127.0, 128.0, 129.0,
      200.0,
    ],
    {
      label: t('Information lower bound', '信息下界'),
      tex: String.raw`\log_2(@x)`,
      compute: (x) => Math.log2(x),
    },
    {
      label: t('Whole bits required', '最少整位数'),
      tex: String.raw`\lceil @a\rceil`,
      compute: (_x, a) => Math.ceil(a),
    },
    {
      label: t('Available words', '可用编码数'),
      tex: String.raw`2^{@b}`,
      compute: (_x, _a, b) => 2 ** b,
    },
  ),
} satisfies Review;
