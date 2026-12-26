import { t, type Review } from './review';

export default {
  id: 'adam-method-stochastic-optimization',
  edition: 'ICLR 2015 · arXiv 1412.6980v9',
  question: t('Why can the first step be three times too large?', '第一步为什么可能迈大了三倍？'),
  baseline: t(
    'A rare word can go through thousands of batches without an update. One global learning rate is hard to tune for both rare and frequent features. AdaGrad keeps every squared gradient, so an early spike can affect the denominator forever. Adam gives newer observations more weight.',
    '一个生僻词可能几千批都没有更新。只设一个学习率，很难让生僻词和常用词都合适。AdaGrad 累加历次梯度的平方，早期的一个尖峰能一直留在分母里。Adam 让新观测占更大的权重。',
  ),
  mechanism: t(
    'For each weight, start two averages at zero. Mix the old value with the current gradient g using weights β₁ and 1 − β₁ to obtain m. Repeat with g² and β₂ to obtain v. This is a raw second moment. Subtracting the squared mean would give a different quantity. Correct for the missing history before dividing. The small ε stays outside the square root.',
    '每个权重配两个从零起步的平均数。用 β₁ 和 1 − β₁ 分别加权旧值和本次梯度 g，得到 m。对 g² 用 β₂ 重复这个过程，得到二阶原点矩 v。这里没有减去均值的平方。先校正缺少的历史权重，再相除。很小的 ε 加在根号外。',
  ),
  formula: String.raw`\Delta\theta_t=-\alpha\,\frac{m_t/(1-\beta_1^t)}{\sqrt{v_t/(1-\beta_2^t)}+\epsilon}`,
  walk: t(
    'Take g = 2, β₁ = 0.9 and β₂ = 0.999. Step one stores m = 0.2 and v = 0.004. Dividing without correction gives 0.2/√0.004 ≈ 3.16. Correct the two averages and the ratio becomes 2/√4 = 1, ignoring ε. With a changing gradient, this correction removes the effect of starting at zero. It cannot reconstruct a stationary signal where none exists.',
    '取 g = 2、β₁ = 0.9、β₂ = 0.999。第一步保存 m = 0.2、v = 0.004。不校正就相除是 0.2/√0.004 ≈ 3.16。校正后，忽略 ε 得到 2/√4 = 1。梯度一直变时，这一步能补偿从零起步的影响，却不能让变化的信号变成平稳信号。',
  ),
  experiment: t(
    'Figure 1 tracks training negative log likelihood. With batches of 128 on MNIST, Adam and momentum SGD progressed similarly. For sparse IMDB reviews encoded with a 10,000-word vocabulary, Adam kept pace with AdaGrad. The authors selected settings by grid search. Figure 4 isolates the correction on a variational autoencoder with 500 hidden units and a 50-dimensional latent variable. At 10 and 100 epochs they compare losses across step sizes. With β₂ close to 1, uncorrected runs could become unstable early. These plots give no matched hardware timing or held-out accuracy.',
    '图 1 跟踪训练负对数似然。在 MNIST 上每批 128 个样本，Adam 和带动量的 SGD 进展接近。把 IMDB 影评编码为 10,000 维的稀疏词袋时，Adam 跟得上 AdaGrad。作者用网格搜索选参数。图 4 用含 500 个隐藏单元、50 维潜变量的变分自编码器单独考查校正，在第 10 和 100 轮比较不同步长下的损失。β₂ 接近 1 时，不校正的训练早期可能失稳。这些图未给出同硬件计时或留出集准确率。',
  ),
  comparison: {
    kind: 'example',
    title: t('What if you skip the correction?', '去掉校正，第一步有多大？'),
    metric: t('Step magnitude divided by α', '步长绝对值除以 α'),
    unit: '×',
    precision: 3,
    direction: 'neutral',
    rows: [
      [t('Corrected', '已校正'), 1],
      [t('β₂ = 0.99', 'β₂ = 0.99'), 1],
      [t('β₂ = 0.999', 'β₂ = 0.999'), 3.162],
      [t('β₂ = 0.9999', 'β₂ = 0.9999'), 10],
    ],
    pair: [0, 2],
    at: t(
      'First step, g = 2, β₁ = 0.9, ε omitted. All β₂ rows omit both corrections. Their ratio is 0.1/√(1 − β₂).',
      '第一步，g = 2，β₁ = 0.9，忽略 ε。标 β₂ 的三行均去掉两项校正，计算式是 0.1/√(1 − β₂)。',
    ),
  },
  interpretation: t(
    'The two errors can cancel. At β₂ = 0.99 the uncorrected first step happens to be the right size. Looking only at that run would hide the issue. The chart computes a single update. Figure 4 measures the consequences over many updates.',
    '两项偏差可能抵消。β₂ = 0.99 时，没校正的第一步碰巧大小合适。只看这次会漏掉问题。图中手算的是一次更新，论文图 4 测的是多次更新后的结果。',
  ),
  caveat: t(
    'The original convergence argument has a gap. Reddi and colleagues constructed an online convex sequence where occasional large gradients lose their influence too quickly and average regret stays positive. A falling training curve on MNIST cannot establish a theorem about every sequence.',
    '原论文的收敛论证存在缺口。Reddi 等人构造了一个在线凸优化序列，偶发的大梯度影响衰减太快，平均遗憾仍为正。MNIST 上的训练曲线下降，无法证明对所有序列都成立的定理。',
  ),
  next: {
    title: 'On the Convergence of Adam and Beyond · Reddi, Kale & Kumar (2018)',
    url: 'https://arxiv.org/pdf/1904.09237v1',
    where: t('Theorem 1, Section 4 and Algorithm 2', '定理 1、第 4 节与算法 2'),
    lesson: t(
      'AMSGrad keeps a coordinate-wise running maximum of the second-moment estimate. Compare its denominator after a spike with Adam’s decaying one.',
      'AMSGrad 为每个坐标保留二阶矩估计的历史最大值。出现尖峰后，对照它和 Adam 不断衰减的分母。',
    ),
  },
  checks: [
    [
      t(
        'If the next gradient is zero, does the parameter stop?',
        '下一步梯度为零，参数就不动了吗？',
      ),
      t(
        'No. With m = 0.2 from the previous step and β₁ = 0.9 the new numerator before correction is still 0.18. The denominator is positive, so an update remains.',
        '还会动。前一步 m = 0.2，β₁ = 0.9，新分子在校正前仍有 0.18。分母为正，更新量就不为零。',
      ),
    ],
    [
      t(
        'Does matching the training loss in fewer updates guarantee lower cost?',
        '用更少步达到同样的训练损失，成本一定更低吗？',
      ),
      t(
        'Each weight needs two running values and extra arithmetic. Count bytes moved, measure time per update on the same device and compare at a fixed validation target.',
        '每个权重要多存两个数，还要额外计算。应统计搬运的字节数，测同一设备的单步耗时，再比较达到同一验证目标的成本。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 1 and Sections 2–3, 5 and 6.1–6.4, especially Figures 1 and 4 (PDF pp. 2–3 and 5–8).',
    '算法 1、第 2–3、5、6.1–6.4 节，尤其是图 1 和图 4（PDF 第 2–3、5–8 页）。',
  ),
} satisfies Review;
