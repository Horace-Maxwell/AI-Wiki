import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'outrageously-large-neural-networks',
  edition: 'ICLR 2017 · arXiv 1701.06538v1',
  question: t(
    'Can a larger language model do less work on each word?',
    '语言模型更大，每读一个词反而能少算吗？',
  ),
  baseline: t(
    'Imagine paying every specialist to read every word. A wider dense layer pays that bill on each pass. Shazeer and colleagues put a bank of feedforward networks between recurrent layers. A small gate chooses which networks actually run for this input.',
    '假设每个词都要交给全体专家处理。加宽稠密层，每次都要支付这笔计算费。Shazeer 等人在循环层之间放了一组前馈网络，用一个小门控网络决定这次让谁工作。',
  ),
  mechanism: t(
    'For input vector x, score each expert. During training, add Gaussian noise with a learned scale to encourage exploration. Keep the largest k scores, set the others to negative infinity, then normalize with softmax. Expert i maps x to a vector Eᵢ of the same output width as its peers. Its gate Gᵢ scales every coordinate of that vector. Zero weight means we can skip the call.',
    '给定输入向量 x，先给专家打分。训练时加入高斯噪声，噪声幅度也要学习，让更多专家有机会入选。只留最高的 k 个分数，其余设为负无穷，再做 softmax 归一化。专家 i 把 x 映射成向量 Eᵢ，各专家输出同宽。门值 Gᵢ 乘到它的每个分量上。权重为零就能跳过计算。',
  ),
  formula: String.raw`\begin{aligned}G&=\operatorname{softmax}(\operatorname{TopK}(H,k))\\y&=\sum_i G_i E_i(x)\end{aligned}`,
  walk: t(
    'Hold the chosen pair fixed. Their scores differ by 1, so the weight ratio is e to 1. The higher scorer gets about 0.731. With outputs 6 and 2 the mix is 2 + 4 × 0.731 ≈ 4.924. Changing the gap redistributes work already selected. Increasing k also changes how many experts run.',
    '先固定入选的两个专家。分差为 1，权重比是 e 比 1，领先者约占 0.731。若输出为 6 和 2，混合结果是 2 + 4 × 0.731 ≈ 4.924。调分差会改变已选输出的占比。增大 k 还会改变运行的专家数。',
  ),
  experiment: t(
    'On the 1 Billion Word language modeling benchmark, compare the test perplexity column after 10 epochs. Lower perplexity means a smaller geometric mean inverse probability for the true words. The low-budget mixture used 16 K40 GPUs for 15 hours. The earlier result lists 32 K40s for 59 hours. At 8.9 versus 151 million operations per step, the comparison excludes embeddings and output softmax.',
    '在十亿词语言建模基准上，选训练 10 轮后的测试困惑度。困惑度是正确词概率倒数的几何平均，越小越好。低预算混合模型用 16 块 K40 跑了 15 小时，旧结果列出 32 块 K40 和 59 小时。每步操作量分别为 8.9 和 151 百万次，这个口径扣除了嵌入与输出 softmax。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How far does each budget get in ten passes?', '读十遍语料，各档预算能到哪里？'),
    metric: t('Test perplexity', '测试困惑度'),
    unit: '',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Earlier best', '此前最佳'), 34.7],
      [t('Low', '低预算'), 34.1],
      [t('Medium', '中预算'), 31.3],
      [t('High', '高预算'), 28.0],
    ],
    pair: [0, 3],
    at: t('Table 1, 10 epochs, first score column', '表 1，10 轮，第一列分数'),
  },
  interpretation: t(
    'The low-budget run gains 0.6 points while using about 5.9% of the counted operations. If you read 30.6 in the previous-work row you have moved to 100 epochs. That comparison would give a different answer.',
    '低预算模型降低了 0.6，计入的运算量约为旧结果的 5.9%。旧工作一行的 30.6 属于 100 轮那一列。拿它比较就换了问题。',
  ),
  caveat: t(
    'A busy expert can delay a whole batch. The paper penalizes imbalance in both summed gate weight and expected traffic. Even on a separate 100-billion-word news corpus, perplexity deteriorated on going from 65,536 to 131,072 experts. Memory, communication and examples per expert still matter.',
    '一个繁忙的专家就能拖慢整批。论文同时惩罚门值总量和预计调用量的不均衡。即使换成另一个千亿词新闻语料库，专家从 65,536 个增至 131,072 个时，困惑度也变差了。显存、通信和每位专家分到的样本都有限。',
  ),
  next: {
    title:
      'Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity',
    url: 'https://jmlr.org/papers/volume23/21-0998/21-0998.pdf',
    guide: 'switch-transformers',
    where: t('Switch routing, pp. 4–6, especially Figure 3', '第 4–6 页的 Switch 路由，重点看图 3'),
    lesson: t(
      'Switch sends each token to one expert and retains its router probability. Compare the resulting capacity calculation with sending several copies of a token.',
      'Switch 每个词元只派给一位专家，同时保留路由概率。对比两者的容量计算，看看同一词元发多份时多占了什么。',
    ),
  },
  checks: [
    [
      t(
        'If both experts return 6, can the score gap change this coordinate?',
        '若两位专家都输出 6，改变分差能改变这一维吗？',
      ),
      t(
        'No. Their normalized weights sum to 1. Both endpoints and every mixture give 6.',
        '不能。归一化后的权重之和为 1，两个端点和中间的混合结果都是 6。',
      ),
    ],
    [
      t(
        'Does doubling the expert bank at fixed k double all arithmetic?',
        '固定 k，专家库增大一倍，总运算量也翻倍吗？',
      ),
      t(
        'The selected networks still run k times at the same width. Scoring a larger bank, moving tokens and storing weights can cost more.',
        '同宽的入选网络仍只算 k 次。但给更多专家评分、搬运词元和存储权重可能更贵。',
      ),
    ],
  ],
  locations: t(
    'Equations 1, 3–7. Table 1 and Figure 3 on p. 7. Section 5.2 on p. 8.',
    '公式 1、3–7。第 7 页表 1、图 3。第 8 页第 5.2 节。',
  ),
  model: trace(
    'system',
    t('How does the gate mix two answers?', '门怎样混合两个答案？'),
    t('Score gap A − B', '分差 A − B'),
    t(
      'Teaching example. Expert A returns 6 and B returns 2. Both are already selected. Give A a larger lead or let B win.',
      '教学算例。专家 A 返回 6，B 返回 2。两位都已入选。可以让 A 拉开分差，也可以让 B 领先。',
    ),
    4,
    [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0],
    {
      label: t('Odds for A', 'A 的相对胜算'),
      tex: String.raw`e^{@x}`,
      compute: (x) => Math.exp(x),
    },
    {
      label: t('Weight on A', 'A 的权重'),
      tex: String.raw`\frac{@a}{1+@a}`,
      compute: (_x, a) => a / (1 + a),
    },
    {
      label: t('Mixed output', '混合输出'),
      tex: String.raw`2+4\cdot @b`,
      compute: (_x, _a, b) => 2 + 4 * b,
    },
  ),
} satisfies Review;
