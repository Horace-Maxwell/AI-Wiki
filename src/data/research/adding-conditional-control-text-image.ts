import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'adding-conditional-control-text-image',
  edition: 'arXiv 2302.05543v1',
  fullText: 'https://arxiv.org/pdf/2302.05543v1',
  question: t(
    'How can a branch that contributes zero ever start learning?',
    '一个贡献为零的分支，怎么学得起来？',
  ),
  baseline: t(
    'A caption can ask for a bicycle yet leave its pose and position open. A sketch can specify both. ControlNet adds spatial conditions to an existing image denoiser while preserving its initial output. That creates a puzzle about how gradients reach the new branch.',
    '一句话可以要求画自行车，却没交代姿态和位置。草图能同时给出这两项。ControlNet 给已有图像去噪器添加空间条件，并保留初始输出。于是有个问题，梯度怎么进入新分支？',
  ),
  mechanism: t(
    'Freeze a block F and make a trainable copy G. Inject the condition c through a zero-initialized 1 × 1 convolution Z₁. Send the copy’s output through another such layer Z₂ and add it back. In one scalar channel with no bias, write the outer projection as weight w times feature h. Its derivative with respect to w is h even at zero.',
    '冻结模块 F，做一份可训练副本 G。条件 c 经过零初始化的 1 × 1 卷积 Z₁ 注入。副本输出再经同类层 Z₂ 加回原路。看无偏置的单个标量通道，外层投影是权重 w 乘特征 h。即便 w 为零，对 w 的导数仍是 h。',
  ),
  formula: String.raw`\begin{aligned}y&=F(x)+Z_2(G(x+Z_1(c)))\\y_{\rm toy}&=4+wh\\\partial_w L&=(\partial_y L)h,\qquad \partial_h L=(\partial_y L)w\end{aligned}`,
  walk: t(
    'With h = 3, w = 0 and upstream derivative −2, the weight gradient is −6 while the feature gradient is 0. One gradient step of size 0.1 moves w to 0.6. Holding h fixed, the output becomes 5.8. The next backward pass can reach the copy.',
    '取 h = 3、w = 0，上游导数为 −2。权重梯度是 −6，特征梯度是 0。按步长 0.1 更新一次，w 变成 0.6。若 h 不变，输出变成 5.8。下次反传就可能到达副本。',
  ),
  experiment: t(
    'The Stable Diffusion implementation copies 12 encoding blocks and one middle block. The authors report about 23% more GPU memory and 34% more time per training iteration on one A100 PCIe 40 GB. Figure 21 shows an example of condition following emerging during training. The text mentions 5,000 to 10,000 steps at learning rate 0.00001.',
    'Stable Diffusion 实现复制 12 个编码块和一个中间块。作者在单张 A100 PCIe 40 GB 上报告，显存约增加 23%，每次训练迭代耗时约增加 34%。图 21 展示训练中逐渐出现遵循条件的例子。正文提到学习率为 0.00001 时，突变可出现在 5,000 到 10,000 步之间。',
  ),
  comparison: {
    kind: 'example',
    title: t('How much does a fixed branch add?', '固定特征分支会增加多少？'),
    metric: t('Combined output', '合并输出'),
    unit: '',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('w = 0', 'w = 0'), 4.0],
      [t('w = 0.25', 'w = 0.25'), 4.75],
      [t('w = 0.5', 'w = 0.5'), 5.5],
      [t('w = 1', 'w = 1'), 7.0],
    ],
    pair: [0, 3],
    at: t(
      'Scalar version of Equation 2, base 4, feature 3, no bias',
      '公式 2 的标量版，基线 4，特征 3，无偏置',
    ),
  },
  interpretation: t(
    'At w = 0 the base output passes through unchanged. At w = 1 the branch adds exactly 3. This diagram measures the signal on one connection. Image quality requires a separate test.',
    'w = 0 时基线输出原样通过。w = 1 时分支恰好加 3。图中测的是一条连接上的信号。图像质量需要另做测试。',
  ),
  caveat: t(
    'Selected pictures cannot establish a universal convergence step. Measure agreement with held-out conditions and image diversity across seeds, especially when a caption conflicts with a sketch.',
    '选出的图片无法确定普遍适用的收敛步数。应在留出条件上检查一致性，并跨随机种子测多样性，尤其要看文字与草图冲突的情况。',
  ),
  next: {
    title: 'High-Resolution Image Synthesis with Latent Diffusion Models',
    url: 'https://arxiv.org/pdf/2112.10752v2',
    guide: 'high-resolution-image-synthesis-latent',
    where: t('Latent Diffusion, Figure 3 and Section 3.3', '潜空间扩散，图 3 与第 3.3 节'),
    lesson: t(
      'Follow text through cross-attention in the original network. Compare those word–image associations with spatial residuals injected into several resolutions here.',
      '沿原网络的交叉注意力追踪文本。把这些图文对应关系与这里注入多个分辨率的空间残差比较。',
    ),
  },
  checks: [
    [
      t('What if the feature h is also zero?', '特征 h 也为零会怎样？'),
      t(
        'This scalar weight gets no gradient on that example. A bias or other examples with nonzero features can still produce updates.',
        '这个样本给标量权重的梯度为零。偏置或特征非零的其他样本仍可产生更新。',
      ),
    ],
    [
      t(
        'Does freezing the original weights remove all training cost?',
        '冻结原权重会让训练开销消失吗？',
      ),
      t(
        'The forward computation and trainable copy remain. The measured overhead depends on which activations and gradients the implementation retains.',
        '前向计算与可训练副本仍在。实测额外开销取决于实现保留了哪些激活与梯度。',
      ),
    ],
  ],
  locations: t(
    'Equation 2 and the gradient calculation on pp. 4–5, Section 3.2 on p. 7 and Figure 21 in Section 4.3.',
    '第 4–5 页公式 2 与梯度计算，第 7 页第 3.2 节与第 4.3 节图 21。',
  ),
  model: trace(
    'system',
    t('What opens the gate after the first update?', '第一次更新怎样打开门？'),
    t('Incoming derivative', '传入导数'),
    t(
      'Start at weight zero, feature 3, learning rate 0.1 and base output 4. Vary the incoming loss derivative. Keep the feature fixed for this one step.',
      '权重从零出发，特征为 3，学习率 0.1，基线输出为 4。调节传来的损失导数，这一步固定特征。',
    ),
    2,
    [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    { label: t('Weight gradient', '权重梯度'), tex: String.raw`3\cdot @x`, compute: (x) => 3 * x },
    {
      label: t('New weight', '新权重'),
      tex: String.raw`-0.1\cdot @a`,
      compute: (_x, a) => -0.1 * a,
    },
    {
      label: t('Next output', '下次输出'),
      tex: String.raw`4+3\cdot @b`,
      compute: (_x, _a, b) => 4 + 3 * b,
    },
  ),
} satisfies Review;
