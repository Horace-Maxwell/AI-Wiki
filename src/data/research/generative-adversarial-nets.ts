import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'generative-adversarial-nets',
  edition: 'NeurIPS 2014 · arXiv 1406.2661v1',
  question: t(
    'Does a discriminator at 50% mean training succeeded?',
    '判别器只有 50% 的把握，就算训练成功了吗？',
  ),
  baseline: t(
    'A counterfeiter improves by watching which details fool an inspector. But a careless inspector can also wave everything through. The GAN argument depends on how good the discriminator is for the current generator.',
    '造假者会根据检查员容易被哪些细节骗过而改进。可是粗心的检查员也可能全部放行。GAN 的论证取决于判别器面对当前生成器时究竟有多强。',
  ),
  mechanism: t(
    'The generator maps random noise to samples. The discriminator estimates the probability of a real origin under equal class priors. For fixed generator, maximize p log D + q log(1 − D) at a location with data density p and generated density q. Setting its derivative p/D − q/(1 − D) to zero gives the optimal score wherever p + q is positive.',
    '生成器把噪声变成样本。在类别先验均等时，判别器估计样本来自真实数据的概率。固定生成器，在真实密度 p、生成密度 q 处最大化 p log D + q log(1 − D)。令导数 p/D − q/(1 − D) 为零，只要 p + q 为正就能得到最优分数。',
  ),
  formula: String.raw`\begin{aligned}D^*(x)&=\frac{p(x)}{p(x)+q(x)}\\V(D^*,G)&=-\log 4+2\,{\rm JS}(p\Vert q)\end{aligned}`,
  walk: t(
    'In one bin let real probability be 0.6 and generated probability 0.2. The optimal score is 0.6/0.8 = 0.75. The generator supplies too few points there. Increase its mass to 0.6 and the score becomes 0.5. Matching that one bin leaves other bins to check.',
    '某个区间真实概率为 0.6，生成概率为 0.2，最优分数是 0.6/0.8 = 0.75。生成器在这里给得太少。把概率增至 0.6，分数变为 0.5。一个区间相符，其他区间仍需检查。',
  ),
  experiment: t(
    'Theorem 1 concerns an optimal discriminator and unrestricted distributions. The experiment instead fits Gaussian Parzen windows to generated samples and evaluates test log likelihood under that fitted density. On real-valued MNIST, Table 1 reports 225 ± 2 for adversarial nets and 214 ± 1.1 for Deep GSN. These errors describe the estimated means.',
    '定理 1 讨论最优判别器和不受参数化限制的分布。实验则给生成样本套上高斯 Parzen 窗，再用拟合密度计算测试对数似然。实值 MNIST 上，表 1 的对抗网络为 225 ± 2，Deep GSN 为 214 ± 1.1。误差描述均值的估计。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which proxy likelihood was highest on digits?', '数字图像上哪种方法的代理似然最高？'),
    metric: t('Parzen log likelihood', 'Parzen 对数似然'),
    unit: '',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('Stacked CAE', 'Stacked CAE'), 121.0],
      [t('Deep GSN', 'Deep GSN'), 214.0],
      [t('GAN', 'GAN'), 225.0],
    ],
    pair: [0, 2],
    at: t('Table 1, real-valued MNIST test estimates', '表 1，实值 MNIST 测试估计'),
  },
  interpretation: t(
    'The chart measures the fitted density, which depends on the kernel width. The ordering changes on the Toronto Face Database, where stacked CAE scores 2,110 and the adversarial net 2,057. Scores on different datasets have different scales.',
    '图中测的是拟合密度，它依赖核宽。换到多伦多人脸库，排序改变，堆叠 CAE 得 2,110，对抗网络得 2,057。不同数据集的分数尺度也不同。',
  ),
  caveat: t(
    'A finite discriminator that outputs one half everywhere may be undertrained. Alternating gradient steps give no guarantee that it reaches its best response before the generator changes. Missing a mode can be hard to see from a few appealing samples.',
    '有限判别器处处输出一半，可能只是没练好。轮流更新梯度并不保证生成器改变前判别器已达最优。只看几张漂亮图片也难以发现漏掉的模式。',
  ),
  next: {
    title: 'Wasserstein GAN',
    url: 'https://arxiv.org/pdf/1701.07875v3',
    guide: 'wasserstein-gan',
    where: t('Wasserstein GAN, Example 1 and Figure 1', 'Wasserstein GAN 例 1、图 1'),
    lesson: t(
      'The later paper moves one distribution a tiny distance off another. The supports separate immediately, yet transport distance changes smoothly with the displacement. This explains why the choice of discrepancy matters.',
      '后文让一个分布相对另一个平移一点。支撑集立刻分开，搬运距离却随位移平滑改变。由此能看出差异度量为什么重要。',
    ),
  },
  checks: [
    [
      t(
        'If both densities vanish at x, what is the required score?',
        '两种密度在 x 都是零，分数必须是多少？',
      ),
      t(
        'The location has zero weight in the objective. The ratio is undefined there and the optimum does not constrain that value.',
        '该点对目标的权重为零。比值无定义，最优条件也不约束这里的取值。',
      ),
    ],
    [
      t(
        'Why can a generator sample without reporting an exact likelihood?',
        '生成器为什么能采样却不直接给出精确似然？',
      ),
      t(
        'It specifies how to transform noise into a sample. Integrating over all noise values that could have produced a given observation is a different problem.',
        '生成器规定了怎样把噪声变成样本。对所有可能产生该观测的噪声积分，是另一个问题。',
      ),
    ],
  ],
  locations: t(
    'Proposition 1, Theorem 1 and Proposition 2, pp. 4–5. Table 1 and Section 6.',
    '第 4–5 页命题 1、定理 1、命题 2，表 1 和第 6 节。',
  ),
  model: trace(
    'experiment',
    t('Which source is more likely in this bin?', '落到这个区间，更可能来自哪一边？'),
    t('Generated mass q', '生成概率 q'),
    t(
      'In a two-bin example the real distribution puts 0.6 here. The generated distribution puts q here and the rest elsewhere. Sources are equally likely before observing the bin.',
      '用两个区间演示。真实分布在此放 0.6，生成分布在此放 q，剩下放在另一区间。观察前两种来源等可能。',
    ),
    2,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Mixture probability', '混合概率'),
      tex: String.raw`(0.6+@x)/2`,
      compute: (x) => (0.6 + x) / 2,
    },
    {
      label: t('Real and in bin', '真实且落入此区间'),
      tex: String.raw`0.6/2`,
      compute: (_x, _a) => 0.6 / 2,
    },
    {
      label: t('Real given bin', '条件真实概率'),
      tex: String.raw`\frac{@b}{@a}`,
      compute: (_x, a, b) => b / a,
    },
  ),
} satisfies Review;
