import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'qlora',
  edition: 'arXiv 2305.14314v1',
  question: t(
    'Where do the extra bits in a four-bit model come from?',
    '四位模型多出来的那些位存在哪里？',
  ),
  baseline: t(
    'Take a group of weights and divide each by a shared scale. A small code then identifies a level in a lookup table. To recover an approximate weight you need the codebook entry and the scale. Storing that second number for every block can be expensive.',
    '把一组权重分别除以共同的尺度，用短编码指定查找表的一档。还原近似权重时，既要查表，也要找回尺度。每块存一个尺度，合起来开销可不小。',
  ),
  mechanism: t(
    'QLoRA stores a frozen base in NF4. The levels reflect a normal distribution. Dequantize a block for computation and add a trainable low-rank update BA to the base transformation. Gradients pass through the frozen transformation to earlier layers but only the adapters learn. Double quantization compresses the scales themselves. A paged optimizer handles transient memory pressure separately.',
    'QLoRA 用 NF4 存储冻结的底座，码本取值参考正态分布。计算时将块反量化，在底座变换上加可训练的低秩更新 BA。梯度能经冻结变换传回前层，更新的只有适配器。双重量化再压缩尺度本身。分页优化器另行应付暂时的内存压力。',
  ),
  formula: String.raw`\begin{aligned}y&=\operatorname{dequant}(W_4)x+BAx\\b_{\rm scale}&=\frac8B+\frac{32}{256B}\end{aligned}`,
  walk: t(
    'Let B = 64 weights share a scale. One 32-bit scale costs 0.5 bits per weight. Use 8 bits instead and share another 32-bit scale across 256 of those scales. The new overhead is 0.125 + 0.001953125. That saves about 0.373 bits per weight, before storage alignment and other metadata.',
    '取 B = 64 个权重共用一个尺度。32 位尺度平均占每个权重 0.5 位。改存 8 位，再让 256 个这样的尺度共用一个 32 位尺度。新开销为 0.125 + 0.001953125，每个权重约省 0.373 位。此处未计存储对齐和其他元数据。',
  ),
  experiment: t(
    'Table 4 compares adapter tuning on LLaMA at 7, 13, 33 and 65 billion parameters on Alpaca and FLAN v2. The authors evaluate five-shot MMLU test accuracy. The plot uses their mean across sizes and datasets. Separately, they report tuning a 65-billion-parameter model on one GPU with under 48 GB of memory.',
    '表 4 在 70、130、330、650 亿参数的 LLaMA 上，分别用 Alpaca 和 FLAN v2 调适配器，再测五样本提示的 MMLU 测试准确率。图中用作者跨尺寸和数据集的均值。另外，作者报告在单卡上用不到 48 GB 显存微调了 650 亿参数的模型。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which storage format changes the mean?', '存储格式怎样影响平均分？'),
    metric: t('Mean MMLU accuracy', 'MMLU 平均准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('BF16', 'BF16'), 53.0],
      [t('FP4', 'FP4'), 52.2],
      [t('NF4 + DQ', 'NF4 + DQ'), 53.1],
    ],
    pair: [0, 2],
    at: t('Table 4, rightmost mean column, adapter runs', '表 4 最右侧均值列，均为适配器实验'),
  },
  interpretation: t(
    'NF4 with double quantization leads BF16 by 0.1 percentage point on this average. In the 65B FLAN v2 column the two values are 63.9 and 62.5. The average hides variation across settings.',
    '带双重量化的 NF4 均分比 BF16 高 0.1 个百分点。单看 650 亿参数的 FLAN v2 列，两者分别为 63.9 和 62.5。平均值盖住了不同设置间的波动。',
  ),
  caveat: t(
    'Both rows use adapters. Section 8 cautions that matching full 16-bit tuning of every weight at 33B and 65B was unverified. A small mean difference also gives no guarantee for a particular task.',
    '两行都用了适配器。第 8 节提醒，330 亿和 650 亿规模上能否赶上更新全部权重的 16 位微调仍未核实。微小的均分差也不能保证某个任务的表现。',
  ),
  next: {
    title: 'LoRA: Low-Rank Adaptation of Large Language Models',
    url: 'https://arxiv.org/pdf/2106.09685v2',
    guide: 'lora-low-rank-adaptation-large',
    where: t('LoRA, Section 4.1, Equation 3', 'LoRA 第 4.1 节，公式 3'),
    lesson: t(
      'LoRA freezes W and learns two thin matrices. With input width k, output width d and rank r, they store r(k + d) trainable numbers. QLoRA also changes the representation of W.',
      'LoRA 冻结 W，学习两个薄矩阵。输入宽 k、输出宽 d、秩 r 时，可训练数为 r(k + d)。QLoRA 又改了 W 的存储方式。',
    ),
  },
  checks: [
    [
      t('If B doubles, what happens to the scale overhead?', 'B 翻倍，尺度开销怎样变？'),
      t(
        'Both fractions halve. The four bits used by each code remain. Sharing a scale across more varied values can also change the rounding error.',
        '两项都减半，每个编码的四位依旧保留。更多不同的数共用同一尺度也会影响舍入误差。',
      ),
    ],
    [
      t('Does a four-bit file imply four-bit matrix products?', '文件是四位，矩阵乘法就是四位吗？'),
      t(
        'No. Codes are decoded for higher-precision arithmetic. Storage, computation and optimizer state have separate budgets.',
        '编码要先解码，再做较高精度运算。存储、计算、优化器状态各有各的预算。',
      ),
    ],
  ],
  locations: t(
    'Page 5, double quantization and Equation 6. Table 4 on p. 8. Section 8 on p. 15.',
    '第 5 页双重量化和公式 6，第 8 页表 4，第 15 页第 8 节。',
  ),
  model: trace(
    'experiment',
    t('How many bits does one scale cost per weight?', '每个权重分摊多少尺度位？'),
    t('Weights per block', '每块权重数'),
    t(
      'Change the first block size. Keep 256 scales in the second block. The paper uses 64 weights per first block. Other sizes are teaching cases.',
      '改变第一层块大小，第二层固定每块 256 个尺度。原文第一层每块 64 个权重，其他大小用作教学。',
    ),
    3,
    [8.0, 16.0, 32.0, 64.0, 128.0, 256.0, 512.0],
    {
      label: t('Original scale bits', '原尺度位数'),
      tex: String.raw`32/@x`,
      compute: (x) => 32 / x,
    },
    {
      label: t('Two-level scale bits', '两级尺度位数'),
      tex: String.raw`8/@x+\frac{32}{256\cdot @x}`,
      compute: (x, _a) => 8 / x + 32 / (256 * x),
    },
    {
      label: t('Bits saved per weight', '每权重节省位数'),
      tex: String.raw`@a-@b`,
      compute: (_x, a, b) => a - b,
    },
  ),
} satisfies Review;
