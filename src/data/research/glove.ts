import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'glove',
  edition: 'EMNLP, 2014',
  question: t(
    'What can ice and steam tell us that raw word counts hide?',
    '冰和水蒸气的对比能揭示原始词频看不出的什么？',
  ),
  baseline: t(
    'The word water is a sensible neighbor of both ice and steam. Solid is more diagnostic. Comparing how often each context occurs near the two words can cancel out a context word’s general popularity and emphasize what separates the pair.',
    '水既可能出现在冰附近，也可能出现在水蒸气附近。固态更有辨别力。比较同一个上下文在两个词附近出现的相对频率，可以抵消一部分普遍流行度，突出两者的差异。',
  ),
  mechanism: t(
    'Accumulate a window-based co-occurrence count Xᵢⱼ. Fit a word vector w and a context vector u with separate biases b and c. Their dot product plus the biases should approximate log count on observed pairs. A capped weight f reduces the influence of very rare counts and stops growing above a threshold. Conditional ratios motivate the design, while the loss fits log counts.',
    '用窗口累计共现计数 Xᵢⱼ。拟合词向量 w、上下文向量 u 及各自的偏置 b 和 c。对于见过的词对，点积加偏置应逼近计数的对数。带上限的权重 f 降低极少见计数的影响，到阈值后停止增长。条件概率比启发设计，损失实际拟合对数计数。',
  ),
  formula: String.raw`\begin{aligned}P(j\mid i)&=X_{ij}/\sum_k X_{ik}\\f(x)&=\min\{1,(x/x_{\rm max})^{3/4}\}\\J&=\sum_{X_{ij}>0}f(X_{ij})(w_i^\top u_j+b_i+c_j-\log X_{ij})^2\end{aligned}`,
  walk: t(
    'Table 1 gives solid a conditional probability ratio of 8.9 for ice versus steam, compared with 1.36 for water. The natural log ratio for solid is about 2.19. With a single observed count of 16 and threshold 100, the fitting weight is about 0.253.',
    '表 1 中，固态在冰与水蒸气两种条件下的概率比为 8.9，水的比值是 1.36。固态的自然对数比约为 2.19。某个词对若计数为 16，阈值为 100，拟合权重约为 0.253。',
  ),
  experiment: t(
    'Table 2 compares 300-dimensional vectors on analogy questions. Use the authors’ own CBOW and Skip-gram runs, marked with daggers, to match the six-billion-token corpus. A separate GloVe model trained on 42 billion tokens reaches 75.0% overall.',
    '表 2 在类比题上比较 300 维向量。为对齐六十亿词元的语料，选择作者自己跑的、带剑标的 CBOW 和 Skip-gram。另一个用 420 亿词元训练的 GloVe 总准确率为 75.0%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What changes on the same six billion tokens?', '同样六十亿词元上差多少？'),
    metric: t('Overall analogy accuracy', '类比总准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('CBOW†', 'CBOW†'), 65.7],
      [t('SG†', 'SG†'), 69.1],
      [t('GloVe', 'GloVe'), 71.7],
    ],
    pair: [0, 2],
    at: t('Table 2, 300 dimensions, 6B tokens, total column', '表 2，300 维，60 亿词元，总分列'),
  },
  interpretation: t(
    'GloVe leads the matched Skip-gram run by 2.6 percentage points. Using 75.0% as the endpoint would also change corpus size and source. A matched corpus still leaves optimizer and window choices.',
    'GloVe 比对应的 Skip-gram 高 2.6 个百分点。若用 75.0% 作终点，还会改变语料大小和来源。即使语料相同，优化器与窗口选择仍会有差别。',
  ),
  caveat: t(
    'Zero co-occurrences contribute no direct term. Rare words can lack enough observed pairs, and storing the sparse table can be expensive. Similarity tasks need their own evaluation.',
    '零共现项不直接参与目标。罕见词可能没有足够的已观察词对，存稀疏表也可能昂贵。相似度任务还需单独评测。',
  ),
  next: {
    title: 'Enriching Word Vectors with Subword Information',
    url: 'https://aclanthology.org/Q17-1010.pdf',
    guide: 'enriching-word-vectors-subword-information',
    where: t('Subword word vectors, Section 3 and Table 5', '子词词向量，第 3 节与表 5'),
    lesson: t(
      'Character fragments share evidence between spellings even when one word has very few observations. Compare this route to smoothing with a weighting function on observed pairs.',
      '字符片段让不同拼写共享证据，即便某个词只出现过几次。可与对已有词对使用权重函数的平滑方式比较。',
    ),
  },
  checks: [
    [
      t('Why omit zero counts when taking logs?', '取对数时为什么跳过零计数？'),
      t(
        'The logarithm of zero has no finite value. The objective explicitly sums contributions from observed pairs.',
        '零的对数没有有限值。目标显式累加已观察词对的贡献。',
      ),
    ],
    [
      t(
        'Does doubling a count above the cap leave its loss fixed?',
        '超过上限后把计数加倍，损失也固定吗？',
      ),
      t(
        'Only the weight stays at 1. The target logarithm still increases by log 2, which changes the residual in general.',
        '只有权重固定为 1。目标对数仍增加 log 2，通常会改变残差。',
      ),
    ],
  ],
  locations: t(
    'Table 1, weighted least squares and the weighting function in Section 3, Table 2 on p. 6.',
    '表 1、第 3 节的加权最小二乘与权重函数、第 6 页表 2。',
  ),
  model: trace(
    'experiment',
    t('How much error does one pair contribute?', '一个词对贡献多少误差？'),
    t('Observed count', '观测计数'),
    t(
      'Assume the dot product plus biases is 3, and set the count threshold to 100. Move the observed count past the cap.',
      '点积加偏置固定为 3，计数阈值取 100。试着让观测计数越过上限。',
    ),
    4,
    [1.0, 2.0, 4.0, 8.0, 16.0, 20.0, 25.0, 50.0, 75.0, 100.0, 150.0, 200.0],
    {
      label: t('Weight', '权重'),
      tex: String.raw`\min(1,(@x/100)^{3/4})`,
      compute: (x) => Math.min(1, (x / 100) ** 0.75),
    },
    {
      label: t('Residual', '残差'),
      tex: String.raw`3-\ln(@x)`,
      compute: (x, _a) => 3 - Math.log(x),
    },
    {
      label: t('Weighted error', '加权误差'),
      tex: String.raw`@a\cdot @b^2`,
      compute: (_x, a, b) => a * b ** 2,
    },
  ),
} satisfies Review;
