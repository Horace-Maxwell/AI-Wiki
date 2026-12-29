import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'batch-normalization',
  edition: 'ICML 2015',
  question: t(
    'Why does one image’s training output depend on its neighbors in the batch?',
    '训练时一张图的输出为什么会受同批其他图影响？',
  ),
  baseline: t(
    'A hidden feature may arrive at very different scales as earlier layers change. Batch normalization (BN) measures its current center and spread over several examples. The authors proposed this as a way to reduce changing internal distributions. The intervention and their explanation for its success can be evaluated separately.',
    '随着前层变化，一个隐藏特征的尺度可能差别很大。批归一化（BN）跨几个样本测量它当前的中心和离散程度。作者希望借此减少网络内部分布变化。方法的效果与作者解释其成功的理由可以分开检验。',
  ),
  mechanism: t(
    'For one feature in a batch of m, subtract its mean μ and divide by the square root of variance v plus a small ε. Learn a gain γ and offset β. In a convolutional layer include spatial sites within the channel. At inference the paper uses estimated population statistics so a prediction can stand alone.',
    '对一批 m 个样本的某个特征，减去均值 μ，再除以方差 v 加小量 ε 后的平方根。另学增益 γ 与偏移 β。卷积层把同通道的空间位置也纳入统计。推理时论文采用估计的总体统计量，让单个预测可以独立进行。',
  ),
  formula: String.raw`\begin{aligned}\mu&=\frac1m\sum_i x_i,\quad v=\frac1m\sum_i(x_i-\mu)^2\\\hat x_i&=\frac{x_i-\mu}{\sqrt{v+\epsilon}}\\y_i&=\gamma\hat x_i+\beta\end{aligned}`,
  walk: t(
    'Batch values 1, 2 and 3 give μ = 2 and v = 2/3. With unit gain and zero offset the middle value becomes zero. Replace only the last value by 6. The mean becomes 3 and the unchanged middle example now has a negative normalized value.',
    '批内取值 1、2、3 得 μ = 2、v = 2/3。单位增益与零偏移下，中间值变成零。只把末值换成 6，均值就变为 3，没变的中间样本归一化后却成了负值。',
  ),
  experiment: t(
    'The ImageNet Inception comparison uses single-crop validation accuracy. Figure 3 asks how many training steps are needed to reach 72.2%, the original model’s peak. The faster recipes change additional settings including learning rate. BN-x30 reaches a peak of 74.8% while BN-x5 reaches 73.0%.',
    'ImageNet 的 Inception 比较采用单裁剪验证准确率。图 3 问达到原模型最高的 72.2% 需要多少训练步。加速方案还调整了学习率等设置。BN-x30 的峰值为 74.8%，BN-x5 为 73.0%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which recipe gets to 72.2% first?', '哪种方案先达到 72.2%？'),
    metric: t('Millions of training steps', '训练步数（百万）'),
    unit: '',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Inception', 'Inception'), 31.0],
      [t('BN-Baseline', 'BN-Baseline'), 13.3],
      [t('BN-x30', 'BN-x30'), 2.7],
      [t('BN-x5', 'BN-x5'), 2.1],
    ],
    pair: [0, 3],
    at: t(
      'Figure 3, steps in millions to the same validation target',
      '图 3，达到相同验证目标的步数，单位百万',
    ),
  },
  interpretation: t(
    'The ratio 31.0/2.1 is about 14.8. Using BN-Baseline instead gives about 2.33. Neither ratio measures elapsed hours. The earliest arrival and the highest peak belong to different recipes.',
    '31.0/2.1 约为 14.8。改与 BN-Baseline 比则约为 2.33。这两个比值都不衡量实际小时数。最先到达与峰值最高属于不同方案。',
  ),
  caveat: t(
    'Small or correlated batches can give noisy statistics. A mismatch between training and inference statistics can shift predictions. Measuring optimization speed alone cannot identify a unique mechanism for the gain.',
    '小批量或高度相关的批次可能让统计量噪声很大。训练与推理统计量不匹配会改变预测。只测优化速度无法确定收益的唯一机制。',
  ),
  next: {
    title: 'Layer Normalization',
    url: 'https://arxiv.org/pdf/1607.06450v1',
    guide: 'layer-normalization',
    where: t('Layer Normalization, Sections 2–3 and Table 2', '层归一化，第 2–3 节与表 2'),
    lesson: t(
      'Draw examples as rows and features as columns. BN follows a column. Layer normalization follows a row. Change a neighbor in each direction to predict what can influence a fixed entry.',
      '把样本排成行，特征排成列。BN 沿列走，层归一化沿行走。分别沿两个方向改变邻居，预测哪些值会影响固定表项。',
    ),
  },
  checks: [
    [
      t('If every value is equal, what does the layer return?', '若所有值相等，这层输出什么？'),
      t(
        'With positive ε the normalized terms are zero. The affine output equals β.',
        'ε 为正时，归一化项都是零。仿射输出等于 β。',
      ),
    ],
    [
      t(
        'Must inference always see a batch of training examples?',
        '推理总得同时看到一批训练样本吗？',
      ),
      t(
        'No. The inference rule uses stored estimates of the population mean and variance. Those can be folded into a fixed affine transformation.',
        '不必。推理规则使用存好的总体均值与方差估计，可以折叠为固定仿射变换。',
      ),
    ],
  ],
  locations: t(
    'Algorithms 1–2, Sections 4.2.1–4.2.2 and Figures 2–3 on p. 7.',
    '算法 1–2、第 4.2.1–4.2.2 节与第 7 页图 2–3。',
  ),
  model: trace(
    'experiment',
    t('Can an unchanged example change its output?', '样本不动，输出也会变吗？'),
    t('Third example', '第三个样本'),
    t(
      'Batch (1,2,x), γ = 1, β = 0 and ε = 0.01 for visibility. Watch the output for the fixed value 2.',
      '批次为 (1,2,x)，γ = 1、β = 0，为便于观察取 ε = 0.01。看固定值 2 的输出。',
    ),
    6,
    [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    { label: t('Batch mean', '批均值'), tex: String.raw`(3+@x)/3`, compute: (x) => (3 + x) / 3 },
    {
      label: t('Batch variance', '批方差'),
      tex: String.raw`\frac{5+@x^2}{3}-@a^2`,
      compute: (x, a) => (5 + x ** 2) / 3 - a ** 2,
    },
    {
      label: t('Middle output', '中间项输出'),
      tex: String.raw`\frac{2-@a}{\sqrt{@b+0.01}}`,
      compute: (_x, a, b) => (2 - a) / Math.sqrt(b + 0.01),
    },
  ),
} satisfies Review;
