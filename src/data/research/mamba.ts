import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'mamba',
  edition: 'arXiv 2312.00752v1',
  question: t('How can a sequence model decide when to forget?', '序列模型怎样决定何时遗忘？'),
  baseline: t(
    'A fixed filter treats two equal gaps in time alike. A name buried between filler words poses a different problem. The model should keep the name through a long gap, yet be ready to replace it immediately when a new name appears.',
    '固定滤波器对等长的间隔一视同仁。若一个名字埋在很多语气词之间，模型得跨过长间隔记住它，又得在新名字出现时及时替换。',
  ),
  mechanism: t(
    'A state-space layer carries a state h. In Mamba, the input determines the step size Δ, the write coefficients B and the read coefficients C. Discretizing the continuous transition A gives a recurrence. For fixed state width the scan costs linear work in sequence length. The implementation fuses operations to avoid writing the full expanded state to slow memory.',
    '状态空间层维护状态 h。Mamba 用输入决定步长 Δ、写入系数 B 和读取系数 C。将连续转移 A 离散化得到递推。状态宽度固定时，扫描的工作量随序列长度线性增长。实现上融合运算，避免把完整展开状态写回慢速存储。',
  ),
  formula: String.raw`\begin{aligned}h_t&=\bar A_t h_{t-1}+\bar B_t x_t\\ y_t&=C_t h_t,\quad\bar A_t=e^{\Delta_t A}\end{aligned}`,
  walk: t(
    'For a scalar with A = −1, B = 1 and input constant over the step, integrating gives old-state weight exp(−Δ) and input weight 1 − exp(−Δ). Starting at 8 and reading 2 with Δ = 1 gives 2 + 6/e ≈ 4.207. At Δ = 0 the state stays at 8. Zero is a limiting case for the positive step parameterization.',
    '取标量 A = −1、B = 1，步内输入恒定。积分得到旧状态权重 exp(−Δ)，输入权重为 1 − exp(−Δ)。旧值 8，读入 2，Δ = 1 时得到 2 + 6/e ≈ 4.207。Δ = 0 时仍为 8。对正步长参数化而言，零是极限情形。',
  ),
  experiment: t(
    'Table 3 compares zero-shot language evaluations after up to 300 billion tokens. Pythia and Mamba share the Pile data, NeoX tokenizer and context length 2,048 here. The average uses six accuracy columns. Pile validation and LAMBADA perplexity are separate. The chart compares the two families at two sizes.',
    '表 3 比较最多训练 3,000 亿词元后的零样本语言表现。这里 Pythia 与 Mamba 同用 Pile、NeoX 分词器和 2,048 的上下文长度。平均分来自六列准确率。Pile 验证困惑度和 LAMBADA 困惑度另列。图表对照两个系列的两档规模。',
  ),
  comparison: {
    kind: 'reported',
    title: t('At the same size, which row leads?', '同等规模时哪一行领先？'),
    metric: t('Mean task accuracy', '任务平均准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Pythia 1.4B', 'Pythia 1.4B'), 55.2],
      [t('Mamba 1.4B', 'Mamba 1.4B'), 59.7],
      [t('Pythia 2.8B', 'Pythia 2.8B'), 59.1],
      [t('Mamba 2.8B', 'Mamba 2.8B'), 63.3],
    ],
    pair: [0, 1],
    at: t('Table 3, Average column, NeoX tokenizer', '表 3 平均分列，NeoX 分词器'),
  },
  interpretation: t(
    'Match the parameter counts first. At 1.4B the gain is 59.7 − 55.2 = 4.5 percentage points. At 2.8B it is 63.3 − 59.1 = 4.2 points. The paper also reports faster batched decoding. A smaller state leaves room for a larger batch, so higher throughput alone tells us little about the wait for a single reply.',
    '先把参数量对齐。在 14 亿参数这组，平均准确率提高了 59.7 − 55.2 = 4.5 个百分点。换成 28 亿参数，两者相差 63.3 − 59.1 = 4.2 个百分点。论文还报告了批量解码的吞吐优势。状态占用越小，一次能处理的请求就越多，单个请求要等多久还得另测。',
  ),
  caveat: t(
    'This experiment does not isolate selection from every other architectural choice. Section 5 discusses the size range and how smooth audio signals can favor a fixed filter. A finite state is also a compression of history.',
    '实验无法把选择机制与所有其他结构选择隔离开。第 5 节讨论了规模范围，以及平滑音频信号有时更适合固定滤波器。有限状态本身也是对历史的压缩。',
  ),
  next: {
    title: 'FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness',
    url: 'https://arxiv.org/pdf/2205.14135v1',
    guide: 'flashattention',
    where: t('FlashAttention, abstract and Algorithm 1', 'FlashAttention 摘要与算法 1'),
    lesson: t(
      'Both exploit fast on-chip memory. FlashAttention keeps the attention operation and changes how it is tiled. Mamba changes the operation that carries context.',
      '两者都利用高速片上存储。FlashAttention 保留注意力计算，改变分块方式。Mamba 改变传递上下文的运算本身。',
    ),
  },
  checks: [
    [
      t(
        'With input equal to the old state, does this scalar step change it?',
        '标量例中，输入等于旧状态时会变吗？',
      ),
      t(
        'No. The two coefficients add to 1, so every mixture gives the same value.',
        '不变。两个系数之和为 1，按任何比例混合都一样。',
      ),
    ],
    [
      t(
        'Why not precompute one convolution kernel for the whole sequence?',
        '为什么不能预先算好一套卷积核供全序列使用？',
      ),
      t(
        'The transitions depend on the actual tokens between two positions. Distance alone cannot determine how much remains.',
        '两个位置之间经过哪些词元会改变转移。只看距离算不出还能保留多少信息。',
      ),
    ],
  ],
  locations: t(
    'Section 3, Algorithm 2 and Theorem 1. Table 3 on p. 13, Section 4.5 on p. 15 and Section 5 on p. 18.',
    '第 3 节、算法 2 与定理 1。第 13 页表 3，第 15 页第 4.5 节和第 18 页第 5 节。',
  ),
  model: trace(
    'system',
    t('How much of 8 survives the next input?', '读入新值后，8 还能留下多少？'),
    t('Step size Δ', '步长 Δ'),
    t(
      'Scalar illustration with old state 8, input 2 and constant input during each step. Vary the time interval. The full layer learns a different interval from each input.',
      '标量演示，旧状态为 8，输入为 2，每一步内输入固定。试着改变时间间隔。完整模型会从各次输入学习不同的间隔。',
    ),
    5,
    [0.0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0],
    {
      label: t('Fraction retained', '保留比例'),
      tex: String.raw`e^{-@x}`,
      compute: (x) => Math.exp(-x),
    },
    {
      label: t('Old contribution', '旧值贡献'),
      tex: String.raw`8\cdot @a`,
      compute: (_x, a) => 8 * a,
    },
    {
      label: t('New state', '新状态'),
      tex: String.raw`@b+2(1-@a)`,
      compute: (_x, a, b) => b + 2 * (1 - a),
    },
  ),
} satisfies Review;
