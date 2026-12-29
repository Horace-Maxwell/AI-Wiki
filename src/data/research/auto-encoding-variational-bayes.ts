import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'auto-encoding-variational-bayes',
  edition: 'ICLR 2014 · arXiv 1312.6114v11',
  question: t('How do you backpropagate through a random draw?', '随机抽样这一步怎么反向传播？'),
  baseline: t(
    'Imagine encoding the same handwritten digit twice. The two latent codes may differ. An ordinary autoencoder picks one code. Here the encoder must learn a distribution over codes, and a decoder must assign probability to the original digit when given a draw.',
    '同一个手写数字编码两次，隐变量可以不同。普通自编码器给出一个编码。这里编码器要学出编码的分布，解码器则根据抽到的编码给原图分配概率。',
  ),
  mechanism: t(
    'Approximate the posterior by a Gaussian with mean μ and diagonal variances σ². Draw independent standard normal noise ε and set z = μ + σ ⊙ ε. This moves randomness into a variable independent of the encoder weights. For a fixed draw the chain rule works through μ and σ. The evidence lower bound rewards expected reconstruction log likelihood and subtracts a KL cost against the prior.',
    '用均值 μ、对角方差 σ² 的高斯分布近似后验。抽独立标准正态噪声 ε，构造 z = μ + σ ⊙ ε。随机性落在与编码器权重无关的变量上。固定一次噪声，就能沿 μ 和 σ 使用链式法则。证据下界奖励期望重建对数似然，并扣去相对先验的 KL 代价。',
  ),
  formula: String.raw`\begin{aligned}\log p_\theta(x)&\ge\mathbb E_q\log p_\theta(x\mid z)\\&\quad-D_{\rm KL}(q_\phi(z\mid x)\Vert p(z))\end{aligned}`,
  walk: t(
    'Take a single coordinate, μ = 1, σ = 0.5 and ε = −2. The sample is 0. Its derivative with respect to μ is 1 and to σ is −2. A decoder can pass a gradient through both. Against a standard normal prior the cost is (μ² + σ² − 1 − log σ²)/2 ≈ 0.818 nats, independent of this particular draw.',
    '只看一维，取 μ = 1、σ = 0.5、ε = −2。抽样结果是 0。它对 μ 的导数为 1，对 σ 为 −2。解码器可以沿两路传回梯度。若先验为标准正态，代价为 (μ² + σ² − 1 − log σ²)/2 ≈ 0.818 纳特，与这一次抽到的值无关。',
  ),
  experiment: t(
    'The paper uses batches of 100 and one noise sample per input. On MNIST digits and Frey Face images Figure 2 tracks the estimated bound per example against training points processed, for multiple latent widths. AEVB reached better bounds faster than wake-sleep in those plots. Figure 3 instead estimates marginal likelihood and adds Monte Carlo EM on smaller training subsets.',
    '论文每批 100 个输入，每个抽一次噪声。图 2 在 MNIST 数字和 Frey Face 人脸图像上改变隐变量宽度，以处理过的样本数为横轴，画单样本下界估计。图中 AEVB 比唤醒睡眠算法更快达到更好的下界。图 3 则估计边缘似然，在较小训练子集上加入蒙特卡洛 EM。',
  ),
  comparison: {
    kind: 'example',
    title: t('How expensive is a displaced mean?', '均值偏离原点要付多少代价？'),
    metric: t('KL to a standard normal, nats', '相对标准正态的 KL（纳特）'),
    unit: '',
    precision: 3,
    direction: 'lower',
    rows: [
      [t('μ = 0', 'μ = 0'), 0.0],
      [t('μ = 0.5', 'μ = 0.5'), 0.125],
      [t('μ = 1', 'μ = 1'), 0.5],
      [t('μ = 2', 'μ = 2'), 2.0],
    ],
    pair: [0, 3],
    at: t(
      'One coordinate with σ = 1. Gaussian KL from Appendix B.',
      '一维，固定 σ = 1，按附录 B 的高斯 KL 计算',
    ),
  },
  interpretation: t(
    'At unit variance the cost reduces to μ²/2. Doubling a nonzero mean quadruples this term. A better reconstruction can outweigh the cost, so the smallest bar need not give the best overall bound.',
    '单位方差时只剩 μ²/2。非零均值翻倍，代价变四倍。重建改善可能抵过代价，因此最短的条形未必对应最好的总下界。',
  ),
  caveat: t(
    'One sample is a noisy estimate of an expectation. Larger batches helped here. A tight bound also depends on how well the approximate posterior fits. Neither a bound nor sharp reconstruction alone establishes realistic new samples.',
    '一次抽样给出有噪声的期望估计。这里较大的批量有帮助。下界是否紧还取决于近似后验的拟合程度。单凭下界或清晰重建都无法保证新样本逼真。',
  ),
  next: {
    title: 'Neural Discrete Representation Learning',
    url: 'https://arxiv.org/pdf/1711.00937v2',
    guide: 'neural-discrete-representation-learning',
    where: t('VQ-VAE, Sections 3.1–3.2 and Figure 1', 'VQ-VAE 第 3.1–3.2 节与图 1'),
    lesson: t(
      'Replacing the Gaussian draw by a nearest code creates a discrete jump. VQ-VAE copies a gradient across the lookup, a different approximation from differentiating a smooth sample path.',
      '把高斯抽样换成最近码字会产生离散跳变。VQ-VAE 跨查表操作复制梯度，和沿光滑抽样路径求导采用了不同近似。',
    ),
  },
  checks: [
    [
      t(
        'If ε is fixed at zero, what derivative reaches σ through z?',
        '若把 ε 固定为零，经 z 传到 σ 的导数是多少？',
      ),
      t(
        'That path contributes zero because ∂z/∂σ = ε. The analytic KL can still depend on σ.',
        '这条路径贡献为零，因为 ∂z/∂σ = ε。解析 KL 仍可能依赖 σ。',
      ),
    ],
    [
      t(
        'Does a larger lower bound imply a larger true log likelihood?',
        '下界增大，真实对数似然一定增大吗？',
      ),
      t(
        'No. The gap can shrink while the true likelihood stays fixed. The gap is the KL from the approximate to the true posterior.',
        '不一定。真实似然不变，间隙也可能缩小。间隙是从近似后验到真实后验的 KL。',
      ),
    ],
  ],
  locations: t(
    'Sections 2.3–2.4, Algorithm 1, Equation 9, Figures 2–3 and Appendix B. The linked v11 is a revision of the ICLR 2014 work.',
    '第 2.3–2.4 节、算法 1、公式 9、图 2–3 和附录 B。链接指向 ICLR 2014 工作的第 11 版修订稿。',
  ),
  model: trace(
    'experiment',
    t('What stays fixed in a random sample?', '抽样时可以固定什么？'),
    t('Standard deviation σ', '标准差 σ'),
    t(
      'Keep μ = 1 and reuse ε = −2. Change only the standard deviation. The last row is the analytic KL against a standard normal.',
      '固定 μ = 1，重复使用 ε = −2。只改变标准差。末行给出相对标准正态的解析 KL。',
    ),
    2,
    [0.125, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0],
    { label: t('Sample z', '样本 z'), tex: String.raw`1-2\cdot @x`, compute: (x) => 1 - 2 * x },
    { label: t('Variance', '方差'), tex: String.raw`@x^2`, compute: (x, _a) => x * x },
    {
      label: t('KL in nats', 'KL（纳特）'),
      tex: String.raw`\frac{@b-\ln @b}{2}`,
      compute: (_x, _a, b) => (b - Math.log(b)) / 2,
    },
  ),
} satisfies Review;
