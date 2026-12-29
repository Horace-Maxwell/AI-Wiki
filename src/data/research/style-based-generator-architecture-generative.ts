import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'style-based-generator-architecture-generative',
  edition: 'CVPR 2019 · arXiv 1812.04948v3',
  fullText: 'https://arxiv.org/pdf/1812.04948v3',
  question: t(
    'Why inject randomness after choosing a face’s style?',
    '已经选了人脸风格，为什么还要往中间加噪声？',
  ),
  baseline: t(
    'A single random vector can affect the pose, freckles and every strand of hair at once. If we want to keep the pose and change only small irregularities, it helps to give different scales separate ways to receive information.',
    '一个随机向量可能同时改变姿势、雀斑和每根头发。若想保留姿势而只改变小细节，可以让不同尺度分别接收信息。',
  ),
  mechanism: t(
    'StyleGAN maps a latent z to an intermediate vector w. Learned affine maps produce one scale s and bias b per channel at each layer. Adaptive instance normalization centers and rescales the spatial values within a channel. The synthesis network starts from a learned constant. Independent noise maps, with learned channel strengths, can supply local variation.',
    'StyleGAN 把隐变量 z 映射成中间向量 w。每层用可学习的仿射变换为每个通道产生尺度 s 和偏置 b。自适应实例归一化在单个通道内对空间值做中心化和缩放。合成网络从可学习常量起步。独立噪声图配上学到的各通道强度，补充局部变化。',
  ),
  formula: String.raw`\operatorname{AdaIN}(x_i,s_i,b_i)=s_i\frac{x_i-\mu(x_i)}{\sigma(x_i)}+b_i`,
  walk: t(
    'A channel containing 2 and 6 has mean 4 and population standard deviation 2. Its normalized values are −1 and 1. At scale 3 and bias 5 they become 2 and 8. The mean follows the bias and the standard deviation follows the absolute scale. This example ignores the small numerical stabilizer.',
    '一个通道含 2 和 6，均值为 4，总体标准差为 2。归一化后为 −1 和 1。尺度为 3、偏置为 5 时变成 2 和 8。均值跟着偏置走，标准差跟着尺度绝对值走。算例忽略微小的数值稳定项。',
  ),
  experiment: t(
    'Table 1 reports the lowest Fréchet inception distance encountered during training, using 50,000 randomly drawn training images as the reference. Follow the FFHQ column from the tuned baseline through mapping and styles, the constant input, noise and mixing regularization. FID compares Gaussian summaries of feature distributions.',
    '表 1 以随机抽取的 50,000 张训练图为参照，报告训练期间最低的弗雷歇初始距离 FID。沿 FFHQ 列从调好参数的基线，依次加入映射与风格、常量输入、噪声、混合正则。FID 比较特征分布的高斯近似。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Which change moved FFHQ FID most after tuning?',
      '调好基线后，哪一步对 FFHQ 的 FID 影响最大？',
    ),
    metric: t('FFHQ FID', 'FFHQ 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('B · tuned', 'B 调参'), 5.25],
      [t('C · styles', 'C 风格'), 4.85],
      [t('D · constant', 'D 常量'), 4.88],
      [t('E · noise', 'E 噪声'), 4.42],
      [t('F · mixing', 'F 混合'), 4.4],
    ],
    pair: [0, 4],
    at: t('Table 1, cumulative variants B–F', '表 1，累积变体 B–F'),
  },
  interpretation: t(
    'D to E lowers FID by 0.46, while E to F lowers it by 0.02. Mixing was designed to reduce reliance on correlated styles across layers. Table 2 tests what happens when several latents are used at inference, a different question from a single FID minimum.',
    'D 到 E 降低 0.46，E 到 F 只降 0.02。混合正则的设计目的是减少对各层风格相关性的依赖。表 2 另测推理时同时用多个隐变量的表现，与只看 FID 最小值回答的问题不同。',
  ),
  caveat: t(
    'These are cumulative changes. Moving noise earlier in the sequence of modifications might produce a different effect. Neither FID nor the normalization equation proves that each learned coordinate controls one human concept.',
    '这些改动逐项累积。若调换加入噪声的顺序，效果可能不同。无论 FID 还是归一化公式，都不能证明每个坐标只控制一个人能说清的概念。',
  ),
  next: {
    title: 'Generative Adversarial Nets',
    url: 'https://arxiv.org/pdf/1406.2661v1',
    guide: 'generative-adversarial-nets',
    where: t('Generative Adversarial Nets, Algorithm 1', '生成对抗网络，算法 1'),
    lesson: t(
      'The original generator already used a random input. Here the question is where randomness enters a multilayer generator and which transformations depend on the shared style.',
      '原始生成器也使用随机输入。这里要追问随机性从多层生成器的哪个位置进入，哪些变换依赖共享风格。',
    ),
  },
  checks: [
    [
      t('What does a scale of zero do?', '尺度设成零会怎样？'),
      t(
        'It removes spatial differences in this operation. Every entry equals the bias before subsequent operations.',
        '这一步消除空间差别。后续运算前，每项都等于偏置。',
      ),
    ],
    [
      t(
        'Would a negative scale make the standard deviation negative?',
        '尺度为负，标准差也为负吗？',
      ),
      t(
        'No. The ordering flips while the standard deviation uses the absolute value of the scale.',
        '不会。数值顺序反转，标准差取尺度的绝对值。',
      ),
    ],
  ],
  locations: t(
    'Figure 1, Equation 1, Tables 1–2 and the mixing discussion on pp. 2–5.',
    '图 1、公式 1、表 1–2 和第 2–5 页的风格混合讨论。',
  ),
  model: trace(
    'experiment',
    t('Which part of a channel changes with style?', '风格改变了通道的哪一部分？'),
    t('Style scale', '风格尺度'),
    t(
      'Use the two normalized entries −1 and 1. The style bias stays at 5. Change the multiplier and watch the contrast reverse.',
      '取两个归一化值 −1 和 1。风格偏置固定为 5。改变乘数，观察对比怎样反转。',
    ),
    7,
    [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    { label: t('First value', '第一项'), tex: String.raw`5-@x`, compute: (x) => 5 - x },
    { label: t('Second value', '第二项'), tex: String.raw`5+@x`, compute: (x, _a) => 5 + x },
    {
      label: t('Absolute contrast', '对比绝对值'),
      tex: String.raw`\lvert @b-@a\rvert`,
      compute: (_x, a, b) => Math.abs(b - a),
    },
  ),
} satisfies Review;
