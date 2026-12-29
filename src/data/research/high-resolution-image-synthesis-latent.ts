import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'high-resolution-image-synthesis-latent',
  edition: 'CVPR 2022 · arXiv 2112.10752v2',
  fullText: 'https://arxiv.org/pdf/2112.10752v2',
  question: t(
    'Must a painter decide every pixel at every step?',
    '画画时每一步都得处理每个像素吗？',
  ),
  baseline: t(
    'A pixel diffusion model repeatedly spends computation on fine texture. Latent diffusion first trains an autoencoder to compress and reconstruct images. The expensive sequence of denoising calls can then operate on a smaller spatial grid, with a decoder rendering the final image once.',
    '像素扩散模型反复在细小纹理上花算力。潜空间扩散先训练自编码器压缩和重建图像。耗时的一系列去噪调用便能在更小的空间网格上进行，最后用解码器一次成图。',
  ),
  mechanism: t(
    'Let E encode the image and f divide each side. Add Gaussian noise ε to the clean latent z with schedule coefficients α and σ. Train a network to estimate that noise. To read a caption y, image features φ supply queries Q while the text encoder τ supplies the keys K and values V after projection. Each image site gets its own weighted blend of words.',
    '编码器 E 把图像每边缩为原来的 1/f。按调度系数 α 和 σ，给干净潜表示 z 加高斯噪声 ε。训练网络估计这份噪声。读取描述 y 时，图像特征 φ 投影成查询 Q，文字编码器 τ 的输出投影成键 K 和值 V。各个图像位置得到各自的词信息加权组合。',
  ),
  formula: String.raw`\begin{aligned}z&=E(x),\quad z_t=\alpha_t z+\sigma_t\epsilon\\L&=\mathbb E\|\epsilon-\epsilon_\theta(z_t,t,\tau(y))\|^2\\Q&=\phi(z_t)W_Q,\quad(K,V)=(\tau(y)W_K,\tau(y)W_V)\\A&=\operatorname{softmax}(QK^\top/\sqrt d)V\end{aligned}`,
  walk: t(
    'At 256 × 256 with f = 8, the latent grid has 32 × 32 = 1,024 sites. If each site attends to 77 text positions, one head needs 78,848 scores at that resolution. The divisor uses the key width d.',
    '256 × 256 图像取 f = 8，潜网格有 32 × 32 = 1,024 个位置。若各位置都看 77 个文本位置，这一分辨率下每个头要算 78,848 个分数。缩放分母使用键的宽度 d。',
  ),
  experiment: t(
    'On the 256 × 256 MS-COCO text-to-image comparison, both LDM-KL-8 entries use 1.45 billion parameters and 250 DDIM steps. The guided row adds classifier-free guidance at scale 1.5. Inception Score rises from 20.03 to 30.29 as FID falls.',
    '在 256 × 256 的 MS-COCO 文生图比较中，两项 LDM-KL-8 都有 14.5 亿参数，均走 250 步 DDIM。引导行采用强度 1.5 的无分类器引导。FID 下降的同时，Inception 分数从 20.03 升到 30.29。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What changes with guidance at fixed grid size?', '固定网格后，引导改变了什么？'),
    metric: t('MS-COCO FID', 'MS-COCO 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('LDM-KL-8', 'LDM-KL-8'), 23.31],
      [t('LDM-KL-8-G', 'LDM-KL-8-G'), 12.63],
    ],
    pair: [0, 1],
    at: t(
      'Table 2, MS-COCO, 250 DDIM steps, lower FID is better',
      '表 2，MS-COCO，250 步 DDIM，FID 越低越好',
    ),
  },
  interpretation: t(
    'The 10.68 point gap compares guidance choices. Both rows already compress by 8 on each side, so this pair cannot isolate the value of compression. Equal sampler steps can require different network work.',
    '10.68 分的差距比较的是引导选项。两行每边都压缩了 8 倍，因此这组数据无法单独衡量压缩的价值。相同采样步数需要的网络计算量也可能不同。',
  ),
  caveat: t(
    'A tiny latent grid may discard lettering or small objects before diffusion starts. Inspect reconstructions at each compression rate alongside generated samples. FID alone cannot certify that a caption was followed.',
    '过小的潜网格可能在扩散前就丢了文字或小物体。比较压缩率时同时检查重建图和生成图。单看 FID 无法确认图像是否遵循描述。',
  ),
  next: {
    title: 'Classifier-Free Diffusion Guidance',
    url: 'https://arxiv.org/pdf/2207.12598v1',
    guide: 'classifier-free-diffusion-guidance',
    where: t(
      'Classifier-Free Diffusion Guidance, sampling algorithm and Table 2',
      '《无分类器扩散引导》的采样算法与表 2',
    ),
    lesson: t(
      'Follow the conditional and empty-caption predictions separately. Their extrapolation explains how the sampler can change image statistics while the latent grid stays fixed.',
      '分别追踪有条件预测和空描述预测。两者的外推解释了潜网格不变时采样器怎样改变图像统计量。',
    ),
  },
  checks: [
    [
      t('Shrink each side to one eighth. Does keeping 1/64 of the spatial sites make the pipeline 64 times as fast?', '长宽各缩至八分之一，空间位置数剩 1/64，整条流程就能快到原来的 64 倍吗？'),
      t(
        'Channel counts, the text pathway, decoder work and hardware utilization also affect time. Count sites first, then measure the pipeline.',
        '通道数、文字分支、解码开销与硬件利用率也影响耗时。先数位置，再实测全流程。',
      ),
    ],
    [
      t('What would swapping the query and key sources change?', '交换查询和键的来源会怎样？'),
      t(
        'The attention output would have one row per text position. Updating an image feature map directly needs a row per image site.',
        '注意力输出将变成每个文本位置一行。直接更新图像特征图需要每个图像位置一行。',
      ),
    ],
  ],
  locations: t(
    'Figure 3 and Section 3.3 on p. 4. Table 2 and the guidance label on p. 6.',
    '第 4 页图 3 和第 3.3 节，第 6 页表 2 及其引导标记。',
  ),
  model: trace(
    'experiment',
    t('How many image–word comparisons fit in one head?', '一个头要比较多少对图文位置？'),
    t('Spatial factor f', '单边压缩倍数 f'),
    t(
      'Start with a 256 × 256 image and 77 text slots. Use one cross-attention head at full latent resolution. Count scores before the softmax.',
      '图像为 256 × 256，文字有 77 个位置。在潜网格原始分辨率只看一个交叉注意力头，数归一化前的分数。',
    ),
    3,
    [1.0, 2.0, 4.0, 8.0, 16.0, 32.0],
    { label: t('Latent side', '潜网格边长'), tex: String.raw`256/@x`, compute: (x) => 256 / x },
    { label: t('Image sites', '图像位置'), tex: String.raw`@a^2`, compute: (_x, a) => a ** 2 },
    {
      label: t('Scores per head', '每头分数数目'),
      tex: String.raw`@b\cdot 77`,
      compute: (_x, _a, b) => b * 77,
    },
  ),
} satisfies Review;
