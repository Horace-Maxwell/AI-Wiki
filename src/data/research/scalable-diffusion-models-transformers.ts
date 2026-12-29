import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'scalable-diffusion-models-transformers',
  edition: 'arXiv 2212.09748v2',
  fullText: 'https://arxiv.org/pdf/2212.09748v2',
  question: t(
    'Why can a smaller patch make a Transformer so much busier?',
    '图块小一点，Transformer 怎么就忙了这么多？',
  ),
  baseline: t(
    'A latent diffusion denoiser has to exchange information across an image. DiT replaces the usual U-Net backbone with Transformer blocks. A patch is the unit that gets to ask a question of every other patch. Smaller patches give finer spatial addresses and a much longer list of questions.',
    '潜空间扩散去噪器要在图像各处交换信息。DiT 用 Transformer 块替换常用的 U-Net 主干。一个图块可以向所有图块提问。图块越小，定位越细，问题清单也长得多。',
  ),
  mechanism: t(
    'Split an I by I latent grid with C channels into nonoverlapping squares of side p, with p dividing I. Project each flattened patch to width d and add position information. In adaLN-Zero, time and class embeddings modulate normalization and residual gates. Zero-initialized gates let each residual block start as an identity map. Predict patch outputs and put the grid back together.',
    '将有 C 个通道的 I 乘 I 潜网格切成互不重叠的正方形，边长 p 整除 I。展平各块，投影到宽度 d，再加入位置信息。在 adaLN-Zero 中，时间和类别嵌入调节归一化与残差门。门初值为零，残差块起初等同于恒等映射。最后预测各块的输出并拼回网格。',
  ),
  formula: String.raw`\begin{aligned}T&=(I/p)^2,\qquad W\in\mathbb R^{p^2 C\times d}\\H&=\operatorname{patchify}(z_t)W+P\\QK^\top&\in\mathbb R^{T\times T},\qquad T^2=(I/p)^4\end{aligned}`,
  walk: t(
    'At I = 32, changing p from 4 to 2 raises the token count from 64 to 256. Each head now has 65,536 possible query–key pairs instead of 4,096. That is 16 times as many pairs, while operations performed once per token grow by a factor of 4 at fixed width.',
    'I = 32 时，p 从 4 改成 2，词元数由 64 变为 256。每头可比较的查询键对从 4,096 增至 65,536。配对数变为 16 倍，宽度固定时逐词元操作量只变为 4 倍。',
  ),
  experiment: t(
    'Figure 8 studies scaling across models. For a different question, hold the backbone fixed in Table 2. On class-conditional ImageNet at 256 × 256, DiT-XL/2 has precision 0.67 and recall 0.67 without guidance. At guidance 1.50 these move to 0.83 and 0.57.',
    '图 8 考察多个模型的规模效应。换个问题，固定表 2 的主干。在 256 × 256 ImageNet 类别条件生成上，无引导的 DiT-XL/2 精确率和召回率均为 0.67。引导为 1.50 时分别变为 0.83 和 0.57。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What changes on the same XL/2 backbone?', '同一 XL/2 主干上有什么变化？'),
    metric: t('ImageNet 256 FID', 'ImageNet 256 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('No guidance', '无引导'), 9.62],
      [t('CFG 1.25', 'CFG 1.25'), 3.22],
      [t('CFG 1.50', 'CFG 1.50'), 2.27],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, DiT-XL/2, 256 × 256, selected guidance scales',
      '表 2，DiT-XL/2，256 × 256，不同引导强度',
    ),
  },
  interpretation: t(
    'Guidance lowers Fréchet Inception Distance by 7.35 at 1.50 relative to the unguided model. The recall drop suggests some of the reference distribution is harder to cover. These rows keep patch size fixed.',
    '引导强度 1.50 相比无引导使弗雷歇 Inception 距离降低 7.35。召回率下降提示参考分布的一些区域更难覆盖。这几行固定了图块大小。',
  ),
  caveat: t(
    'Pair count alone misses projection, feed-forward and decoder costs. Efficient attention kernels can avoid storing the entire score matrix while still evaluating its entries.',
    '配对数没有算投影、前馈和解码开销。高效注意力内核可以算出各项而无需存下整张分数矩阵。',
  ),
  next: {
    title: 'High-Resolution Image Synthesis with Latent Diffusion Models',
    url: 'https://arxiv.org/pdf/2112.10752v2',
    guide: 'high-resolution-image-synthesis-latent',
    where: t('Latent Diffusion, Figure 3 and Section 3.3', '潜空间扩散，图 3 和第 3.3 节'),
    lesson: t(
      'Trace the image through the encoder and decoder in both designs. Changing compression alters the grid entering the denoiser. Changing DiT patch size groups that existing grid differently.',
      '沿两种设计的编码器和解码器追踪图像。改压缩率会改变进入去噪器的网格。改 DiT 图块大小则会对已有网格重新分组。',
    ),
  },
  checks: [
    [
      t('Does the 2 in XL/2 specify two attention heads?', 'XL/2 中的 2 指两个注意力头吗？'),
      t(
        'It gives patch side length in latent cells. The head count is a separate backbone choice.',
        '它表示图块每边占几个潜网格单元。头数是主干的另一项选择。',
      ),
    ],
    [
      t('How could you isolate patch size from guidance?', '怎么分开考查图块大小与引导？'),
      t(
        'Fix the latent encoder, model width and depth, training schedule and sampler settings. Vary p and report both compute and quality. A second comparison can equalize total compute.',
        '固定潜编码器、模型宽深、训练日程与采样设置。只改 p，同时报告计算量和质量。还可再做一次总计算量对齐的比较。',
      ),
    ],
  ],
  locations: t(
    'Figures 4 and 5, the adaLN-Zero design, Figure 8 and Table 2 on p. 9.',
    '图 4、图 5、adaLN-Zero 设计、图 8 与第 9 页表 2。',
  ),
  model: trace(
    'experiment',
    t('How does one patch choice multiply the comparisons?', '图块大小怎样放大比较次数？'),
    t('Patch side p', '图块边长 p'),
    t(
      'One 32 × 32 latent grid, dense self-attention and no extra tokens. Include each patch’s comparison with itself.',
      '一张 32 × 32 潜网格，稠密自注意力，不加额外词元。计入各块和自身的比较。',
    ),
    1,
    [1.0, 2.0, 4.0, 8.0, 16.0, 32.0],
    { label: t('Patches per side', '每边块数'), tex: String.raw`32/@x`, compute: (x) => 32 / x },
    { label: t('Tokens', '词元数'), tex: String.raw`@a^2`, compute: (_x, a) => a ** 2 },
    {
      label: t('Pairs per head', '每头配对数'),
      tex: String.raw`@b^2`,
      compute: (_x, _a, b) => b ** 2,
    },
  ),
} satisfies Review;
