import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'mathematical-theory-communication',
  edition: 'Bell System Technical Journal, 1948',
  question: t(
    'Why does a fair coin tell you more than a nearly predictable one?',
    '为什么公平硬币比几乎可预测的硬币带来更多信息？',
  ),
  baseline: t(
    'An alarm that rings once a month is surprising when it rings. Most days it stays silent, which tells you little. Shannon’s entropy combines the surprise of each possible observation with how often it occurs. It measures uncertainty before a draw, leaving the significance of the alarm to the listener.',
    '一个月才响一次的闹铃，响起来时令人意外。大多数日子它不响，提供的新信息很少。香农熵把每种结果的意外程度和出现频率结合起来，度量观察前的不确定性。闹铃的意义则留给听者判断。',
  ),
  mechanism: t(
    'For outcome probability p, a surprise of −log₂ p bits adds over independent observations because probabilities multiply. Weight each surprise by its probability and sum. An impossible event contributes zero by continuity. The last line gives the entropy of a binary choice with probabilities p and 1 − p.',
    '结果概率为 p 时，意外量是 −log₂ p 比特。独立观察的概率相乘，取对数后意外量可相加。每项乘出现概率再求和。不可能事件按连续极限贡献零。末行给出概率为 p 和 1 − p 的二元选择的熵。',
  ),
  formula: String.raw`\begin{aligned}I_i&=-\log_2 p_i\\H(X)&=\sum_{i:p_i>0}p_i I_i\\h_2(p)&=-p\log_2p-(1-p)\log_2(1-p)\end{aligned}`,
  walk: t(
    'For probabilities 1/2, 1/4 and 1/4, ask first whether the most likely outcome occurred. That costs one binary question. Half the time you need one more question. The mean is 1.5 bits, matching codewords 0, 10 and 11 of lengths 1, 2 and 2.',
    '三个结果概率为 1/2、1/4、1/4。先问最常见的结果有没有出现，用去一个二元问题。一半时间还要多问一次。平均 1.5 比特，对应码字 0、10、11，码长分别为 1、2、2。',
  ),
  experiment: t(
    'Theorem 2 derives entropy up to a unit factor from continuity, increasing uncertainty for more equiprobable options and consistency under splitting a choice into stages. Theorem 11 relates source entropy per second to channel capacity. Below capacity suitable coding can make error frequency arbitrarily small under the model. The existence proof leaves practical code design open.',
    '定理 2 从连续性、等概率选项增多时不确定性增大，以及把选择拆成多阶段仍保持一致这三点，推导出只差单位因子的熵。定理 11 把每秒信源熵和信道容量联系起来。在该模型下，低于容量时适当编码能使错误频率任意小。存在性证明仍把实用编码设计留作问题。',
  ),
  comparison: {
    kind: 'example',
    title: t('Where is a binary outcome hardest to predict?', '二元结果在何处最难预测？'),
    metric: t('Entropy in bits per draw', '每次抽取的熵（比特）'),
    unit: '',
    precision: 3,
    direction: 'neutral',
    rows: [
      [t('p = 0', 'p = 0'), 0.0],
      [t('p = 0.1', 'p = 0.1'), 0.469],
      [t('p = 0.25', 'p = 0.25'), 0.811],
      [t('p = 0.5', 'p = 0.5'), 1.0],
      [t('p = 0.9', 'p = 0.9'), 0.469],
      [t('p = 1', 'p = 1'), 0.0],
    ],
    pair: [0, 5],
    at: t(
      'Binary entropy with log base 2 and zero terms evaluated by limits',
      '二元熵，以 2 为底取对数，零项按极限计算',
    ),
  },
  interpretation: t(
    'Swapping the labels p and 1 − p leaves entropy unchanged. A rare observation can carry more than one bit of surprise even though the average for a binary source cannot exceed one bit per draw.',
    '交换 p 与 1 − p 的标签，熵保持不变。罕见的单次观察可以带来超过一比特的意外量，二元信源每次的平均值却不会超过一比特。',
  ),
  caveat: t(
    'Shannon’s roughly 50% redundancy estimate for written English used patterns extending only about eight letters. It is a historical estimate for a particular modeling horizon. Character entropy alone cannot tell us whether a sentence is true or understood.',
    '香农估计书面英语冗余度约 50%，当时只考虑到约八个字母长的结构。这是特定建模范围下的历史估计。字符熵本身无法说明一句话为真或被理解。',
  ),
  next: {
    title: 'Computing Machinery and Intelligence',
    url: 'https://courses.cs.umbc.edu/471/papers/turing.pdf',
    guide: 'computing-machinery-intelligence',
    where: t('Computing Machinery and Intelligence, Section 1', '《计算机器与智能》第 1 节'),
    lesson: t(
      'Turing restricts the exchange to written answers so an interrogator must judge what is said. Shannon’s question is how to transmit the symbols reliably. The receiver’s interpretation adds another layer of evaluation.',
      '图灵把交流限制在书面回答，让提问者依据内容判断。香农问的是怎样可靠传递符号。接收者如何解释这些符号又多了一层评测。',
    ),
  },
  checks: [
    [
      t(
        'Is a coin with p = 0.1 more informative on heads than a fair coin?',
        '正面概率为 0.1 的硬币出现正面时，比公平硬币更有信息吗？',
      ),
      t(
        'That particular result carries about 3.32 bits of surprise, versus 1 for the fair coin. Averaging over both faces gives only about 0.469 bits.',
        '那一次正面约有 3.32 比特意外量，公平硬币只有 1 比特。但两面按概率平均后，前者只有约 0.469 比特。',
      ),
    ],
    [
      t(
        'Can an average code length of 1.5 require half a physical bit?',
        '平均码长 1.5 要求实际写半个比特吗？',
      ),
      t(
        'Each symbol in the example gets an integer-length code. Averaging many symbols gives a fractional number of bits per symbol.',
        '例子里每个符号的码长都是整数。对很多符号取平均，每个符号的平均比特数就可以是小数。',
      ),
    ],
  ],
  locations: t(
    'Theorem 2 and Figure 7 on p. 11, Section 7 on redundancy and Theorem 11 on p. 22.',
    '第 11 页定理 2 与图 7、第 7 节冗余度、第 22 页定理 11。',
  ),
  model: trace(
    'proof',
    t('Where does the average surprise peak?', '平均意外量在哪里最高？'),
    t('Chance of heads', '正面概率'),
    t(
      'Move the chance of heads. The two terms already include how often each face occurs. Try 0.1, then swap to 0.9 and watch the two contributions exchange places.',
      '改变正面概率。两项已经各自乘过出现概率。先试 0.1，再换成 0.9，观察两项贡献互换。',
    ),
    2,
    [0.01, 0.05, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.9, 0.95, 0.99],
    {
      label: t('Heads contribution', '正面贡献'),
      tex: String.raw`-@x\log_2(@x)`,
      compute: (x) => -x * Math.log2(x),
    },
    {
      label: t('Tails contribution', '反面贡献'),
      tex: String.raw`-(1-@x)\log_2(1-@x)`,
      compute: (x, _a) => -(1 - x) * Math.log2(1 - x),
    },
    {
      label: t('Entropy in bits', '熵（比特）'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
