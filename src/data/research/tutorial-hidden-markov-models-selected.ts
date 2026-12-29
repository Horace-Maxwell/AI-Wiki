import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'tutorial-hidden-markov-models-selected',
  edition: 'Proceedings of the IEEE 1989',
  question: t(
    'How can a recognizer hear a word without seeing which sound state produced each frame?',
    '看不到每帧由哪个发音状态产生，识别器怎么听出词来？',
  ),
  baseline: t(
    'A speaker can hold a vowel for a little longer without changing the word. A hidden Markov model (HMM) separates an unseen path through sound states from the acoustic measurements we observe. Remaining in a state for several frames gives one way to model duration.',
    '说话人把一个元音多拖一会儿，词并没有变。隐马尔可夫模型（HMM）把不可见的声音状态路径与可观察的声学测量分开。连续多帧停在一个状态中，就能表示一部分时长变化。',
  ),
  mechanism: t(
    'The initial distribution π starts the path. Transition aᵢⱼ moves from i to j. Emission likelihood bⱼ scores the next observation under state j. The forward variable α sums probability over all paths reaching j while explaining the observed prefix. Viterbi replaces the sum by a maximum and stores predecessors to recover a best path.',
    '初始分布 π 决定起点。转移 aᵢⱼ 从 i 走到 j。发射似然 bⱼ 给状态 j 下的下一观测打分。前向量 α 汇总解释了已见前缀并抵达 j 的所有路径概率。维特比算法将求和换成取最大，记录前驱以还原最优路径。',
  ),
  formula: String.raw`\begin{aligned}\alpha_1(j)&=\pi_jb_j(o_1)\\\alpha_{t+1}(j)&=b_j(o_{t+1})\sum_i\alpha_t(i)a_{ij}\\P(o_{1:T})&=\sum_j\alpha_T(j)\end{aligned}`,
  walk: t(
    'Suppose the two forward masses are 0.3 and 0.2. Probabilities of moving to state B are 0.4 and 0.8. Before the next emission, B receives 0.12 + 0.16 = 0.28. If the observed symbol has probability 0.5 in B, its new forward mass is 0.14.',
    '设两个前向概率为 0.3 和 0.2，转向状态 B 的概率为 0.4 和 0.8。下一观测到来前，B 收到 0.12 + 0.16 = 0.28。若所见符号在 B 的概率为 0.5，新前向概率为 0.14。',
  ),
  experiment: t(
    'The tutorial separates evaluation, decoding and estimation. Table 2’s connected-digit tests report both digit and whole-string error. In the speaker-independent setting with unknown length, digit error is 1.24% and string error is 2.94%. Supplying the length reduces the latter to 1.75%.',
    '教程分开讨论求似然、解码和参数估计。表 2 的连续数字测试同时报告逐数字与整串错误率。说话人无关且长度未知时，数字错误率为 1.24%，整串为 2.94%。给出长度后，后者降至 1.75%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How often was a whole digit string wrong?', '整串数字有多常出错？'),
    metric: t('String error with unknown length', '长度未知时的整串错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Speaker trained', '说话人已训练'), 0.78],
      [t('Multispeaker', '多说话人'), 2.85],
      [t('Speaker independent', '说话人无关'), 2.94],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, Section VII-C, string error, unknown length (UL) column',
      '第 VII-C 节表 2，整串错误率，长度未知（UL）列',
    ),
  },
  interpretation: t(
    'The first and last settings differ by 2.16 points. One mistaken digit can spoil an entire string. Directly comparing a digit column with a string column would change the unit of evaluation.',
    '首尾设置相差 2.16 个百分点。一个数字出错就可能让整串出错。直接把逐数字列与整串列对比会改变评测单位。',
  ),
  caveat: t(
    'A first-order state sequence and observations conditionally independent given their states simplify computation. Real frames can remain correlated. Long forward products can underflow, so implementations use scaling or log-space sums.',
    '一阶状态序列与给定状态后条件独立的观测简化了计算。真实帧仍可能相关。长前向连乘会下溢，实现时可做缩放或在对数域求和。',
  ),
  next: {
    title:
      'Connectionist Temporal Classification: Labelling Unsegmented Sequence Data with Recurrent Neural Networks',
    url: 'https://www.cs.toronto.edu/~graves/icml_2006.pdf',
    guide: 'connectionist-temporal-classification',
    where: t(
      'Connectionist temporal classification, the path collapse rule and Table 1',
      '连接时序分类，路径折叠规则与表 1',
    ),
    lesson: t(
      'Both methods sum over unobserved paths. CTC uses neural frame probabilities and a blank symbol to represent many alignments for the same transcript. Compare what is summed at one time step.',
      '两者都对不可见路径求和。CTC 用神经网络逐帧概率与空白符表示同一转写的多种对齐。可以比较每个时刻分别累加什么。',
    ),
  },
  checks: [
    [
      t(
        'Is 0.14 already the posterior probability of being in B?',
        '0.14 已经是在 B 的后验概率吗？',
      ),
      t(
        'It is the joint probability of the prefix and B. Divide by the sum of the current forward masses to condition on that prefix.',
        '它是前缀与 B 的联合概率。除以当前所有前向概率之和，才是给定前缀的条件概率。',
      ),
    ],
    [
      t('What does the maximum over paths lose?', '对路径取最大会丢掉什么？'),
      t(
        'All the other ways to explain the observations. The best path’s probability can be much smaller than the total likelihood.',
        '会丢掉其他解释观测的路径。最优路径的概率可以远小于总似然。',
      ),
    ],
  ],
  locations: t(
    'The three HMM problems and forward procedure, Tables 1–2 on PDF pp. 25 and 27, Sections VII-C and VIII-A.',
    'HMM 的三个问题与前向过程、PDF 第 25、27 页表 1–2、第 VII-C 与 VIII-A 节。',
  ),
  model: trace(
    'system',
    t('How much probability arrives at state B?', '有多少概率流入 B？'),
    t('A to B probability', 'A 到 B 的概率'),
    t(
      'Prior forward masses are 0.3 and 0.2. Fix B-to-B probability at 0.8 and B’s emission probability at 0.5. The remaining transition mass goes to A.',
      '已有前向概率 0.3 和 0.2。B 到 B 概率固定 0.8，B 的发射概率固定 0.5。剩余转移质量流向 A。',
    ),
    4,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    { label: t('From A', '来自 A'), tex: String.raw`0.3\cdot @x`, compute: (x) => 0.3 * x },
    {
      label: t('Before emission', '发射之前'),
      tex: String.raw`@a+0.2\cdot0.8`,
      compute: (_x, a) => a + 0.2 * 0.8,
    },
    {
      label: t('Forward mass', '前向概率'),
      tex: String.raw`0.5\cdot @b`,
      compute: (_x, _a, b) => 0.5 * b,
    },
  ),
} satisfies Review;
