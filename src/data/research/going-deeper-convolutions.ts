import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'going-deeper-convolutions',
  edition: 'CVPR, 2015',
  question: t(
    'Why squeeze a picture before looking at it through a bigger window?',
    '为什么要先压缩通道，再用大窗口看图？',
  ),
  baseline: t(
    'A street sign may need a small filter to pick out lettering and a larger one to see its shape. Inception runs several filters in parallel. A naive design sends every channel through every expensive spatial filter. A cheap channel mixer can reduce that bill.',
    '街头标牌可能需要小滤波器看字、大滤波器看轮廓。Inception 并行运行多种滤波器。朴素做法让每个通道都经过昂贵的空间滤波。先用低成本的通道混合层可以节省计算。',
  ),
  mechanism: t(
    'A 1 × 1 convolution mixes channels independently at each location. In an Inception branch it can project C input channels to R channels before a k × k convolution produces F outputs. Pad branches to keep their spatial grids compatible, then concatenate outputs along the channel axis. Here we count multiply–accumulates per output location.',
    '1 × 1 卷积在每个位置独立混合通道。Inception 分支可以先把 C 个输入通道投影到 R 个，再让 k × k 卷积生成 F 个输出。通过填充让各分支网格对齐，最后沿通道轴拼接。这里数每个输出位置的乘加次数。',
  ),
  formula: String.raw`\begin{aligned}M_{\rm direct}&=k^2CF\\M_{\rm reduced}&=CR+k^2RF\\M_{\rm reduced}<M_{\rm direct}&\iff R<\frac{k^2CF}{C+k^2F}\end{aligned}`,
  walk: t(
    'For C = 192, F = 32 and k = 5, a direct branch needs 153,600 operations per site. Project to 16 channels and the two stages cost 3,072 and 12,800. The projection itself is part of the bill.',
    '取 C = 192、F = 32、k = 5，直接卷积每个位置需 153,600 次乘加。先投影到 16 通道，两阶段分别需要 3,072 和 12,800 次。投影本身也要算进账里。',
  ),
  experiment: t(
    'The ImageNet classification experiment also spends computation at evaluation time. Table 3 varies the number of models and image crops. Its most expensive setting applies seven networks to 144 views each, or 1,008 network views for one decision.',
    'ImageNet 分类实验在评测时也花算力。表 3 改变模型数与裁剪数。最贵的设置让七个网络各看 144 个视图，即一次决定用到 1,008 个网络视图。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much can test-time cropping change the error?',
      '测试时增加裁剪能让错误率改变多少？',
    ),
    metric: t('Top-five error', '前五错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('1 × 1', '1 × 1'), 10.07],
      [t('1 × 10', '1 × 10'), 9.15],
      [t('1 × 144', '1 × 144'), 7.89],
      [t('7 × 1', '7 × 1'), 8.09],
      [t('7 × 10', '7 × 10'), 7.62],
      [t('7 × 144', '7 × 144'), 6.67],
    ],
    pair: [0, 5],
    at: t(
      'Table 3, model count × crops per model, ImageNet classification',
      '表 3，模型数 × 每模型裁剪数，ImageNet 分类',
    ),
  },
  interpretation: t(
    'Increasing one model from 1 to 144 crops gains 2.18 percentage points. At 144 crops the additional six models gain 1.22 more. The final challenge score combines architecture with evaluation cost.',
    '一个模型从 1 个裁剪增到 144 个，改善 2.18 个百分点。固定 144 个裁剪，另加六个模型再改善 1.22 个点。最终竞赛成绩同时包含架构与评测开销的影响。',
  ),
  caveat: t(
    'A narrow projection can discard useful information. Branch parallelism, memory transfers and kernel implementation all affect measured speed. The crop comparison cannot isolate the value of the bottleneck.',
    '投影过窄可能丢掉有用信息。分支并行、内存传输与内核实现都影响实测速度。裁剪比较无法单独衡量瓶颈层的价值。',
  ),
  next: {
    title: 'Very Deep Convolutional Networks for Large-Scale Image Recognition',
    url: 'https://www.robots.ox.ac.uk/~vgg/publications/2015/Simonyan15/simonyan15.pdf',
    guide: 'very-deep-convolutional-networks-large',
    where: t('VGG, Section 2.3 and Table 3', 'VGG 第 2.3 节与表 3'),
    lesson: t(
      'Stacking small filters economizes on spatial kernel size. Projecting channels economizes on depth at each site. Compare both designs at a common image resolution and evaluation budget.',
      '叠小卷积节省空间卷积核参数。投影通道节省每个位置参与计算的通道。可以在相同图像分辨率与评测预算下比较。',
    ),
  },
  checks: [
    [
      t('Does a 1 × 1 projection mix adjacent pixels?', '1 × 1 投影会混合相邻像素吗？'),
      t(
        'It uses only channels at one site. The later spatial filter combines sites.',
        '它只用一个位置的通道。后续空间滤波器才合并不同位置。',
      ),
    ],
    [
      t('What if R equals C?', 'R 等于 C 会怎样？'),
      t(
        'The large convolution still receives all C channels and the projection adds C squared operations per site. There is no arithmetic saving.',
        '大卷积仍收到全部 C 个通道，投影每个位置还多花 C 的平方次乘加。算术上没有节省。',
      ),
    ],
  ],
  locations: t(
    'Figure 2, the dimensionality reduction discussion, Tables 2–3 on p. 7.',
    '图 2、降维讨论与第 7 页表 2–3。',
  ),
  model: trace(
    'experiment',
    t('How narrow must the projection be to save work?', '投影多窄才省计算？'),
    t('Projected channels R', '投影通道数 R'),
    t(
      'Use 192 input channels and 32 output channels in a 5 × 5 branch. Count one multiply–accumulate as one operation. Negative savings mean extra work.',
      '5 × 5 分支有 192 个输入、32 个输出通道。一次乘加算一次操作。节省量为负表示额外开销。',
    ),
    1,
    [8.0, 16.0, 24.0, 32.0, 48.0, 64.0, 96.0, 128.0, 144.0, 152.0, 160.0, 176.0, 192.0],
    {
      label: t('Projection cost', '投影开销'),
      tex: String.raw`192\cdot @x`,
      compute: (x) => 192 * x,
    },
    {
      label: t('Branch total', '分支合计'),
      tex: String.raw`@a+25\cdot @x\cdot32`,
      compute: (x, a) => a + 25 * x * 32,
    },
    {
      label: t('Saved per site', '每位置节省'),
      tex: String.raw`153600-@b`,
      compute: (_x, _a, b) => 153600 - b,
    },
  ),
} satisfies Review;
