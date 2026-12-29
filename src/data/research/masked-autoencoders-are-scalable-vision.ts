import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'masked-autoencoders-are-scalable-vision',
  edition: 'CVPR 2022',
  question: t(
    'Why hide three quarters of an image from the most expensive network?',
    '为什么让最贵的网络看不到四分之三的图？',
  ),
  baseline: t(
    'A missing patch can often be guessed by copying nearby pixels. Hide most of the patches and that shortcut gets harder. A masked autoencoder (MAE) also saves computation by letting the large encoder process only the patches that remain visible.',
    '缺一块图时，照抄附近像素常能猜个大概。遮住大部分图块，这条捷径就难走了。掩码自编码器（MAE）还让大型编码器只处理剩余可见图块，节省计算。',
  ),
  mechanism: t(
    'Randomly keep a subset V with positions attached. The encoder receives no placeholder tokens for missing patches. A smaller decoder projects the visible states, restores the original ordering with learned mask tokens and predicts pixels. Compute mean squared reconstruction error on the masked set M only. The normalized variant standardizes pixels within each patch.',
    '随机保留带有位置的子集 V。编码器不接收缺失图块的占位词元。较小解码器投影可见状态，插入可学习的掩码词元恢复顺序，再预测像素。只在被遮集合 M 上计算重建均方误差。归一化版本在各图块内部标准化像素。',
  ),
  formula: String.raw`\begin{aligned}N&=(H/p)(W/p),\quad |V|=N-|M|\\h&=E(x_V),\quad \hat x=D(h,\text{mask tokens})\\L&=\frac1{|M|d}\sum_{j\in M}\|\hat x_j-x_j\|_2^2\end{aligned}`,
  walk: t(
    'A 224 × 224 image with 16 × 16 patches has 196 patch positions. Mask 147 and the encoder sees 49. Patch-to-patch score entries per head drop from 38,416 to 2,401. Here d is the number of pixel values per patch, including channels.',
    '224 × 224 图像切成 16 × 16 的图块，共 196 个位置。遮掉 147 个，编码器看到 49 个。每头图块之间的分数项从 38,416 降至 2,401。这里 d 是每个图块的像素数值个数，含各通道。',
  ),
  experiment: t(
    'In Table 3, MAE pretraining on ImageNet-1K lasts 1,600 epochs and classification uses supervised fine-tuning. At 224 resolution ViT-L improves from 82.6% trained from scratch to 85.9%. ViT-H reaches 86.9% at 224 and 87.8% at 448.',
    '表 3 中 MAE 在 ImageNet-1K 预训练 1,600 轮，分类采用监督微调。分辨率为 224 时，ViT-L 从零训练为 82.6%，预训练后达到 85.9%。ViT-H 在 224 下为 86.9%，在 448 下为 87.8%。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does pretraining add at the same resolution?',
      '同一分辨率下预训练增加多少？',
    ),
    metric: t('ImageNet top-one accuracy', 'ImageNet 首选准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('ViT-L · scratch', 'ViT-L · 从零'), 82.6],
      [t('ViT-L · MAE', 'ViT-L · MAE'), 85.9],
    ],
    pair: [0, 1],
    at: t(
      'Table 3, ViT-L/16, 224 resolution, authors’ scratch implementation',
      '表 3，ViT-L/16，分辨率 224，作者的从零训练实现',
    ),
  },
  interpretation: t(
    'The gain is 3.3 points for ViT-L. A linear probe freezes the encoder, so it asks how directly readable the features already are. A fully fine-tuned result also reflects how the features can adapt.',
    'ViT-L 提升 3.3 个百分点。线性探针冻结编码器，问的是已有特征能否直接读出。全量微调结果还反映特征能如何适应任务。',
  ),
  caveat: t(
    'The 16-fold reduction in patch pairs is only one term in training cost. Projections, feed-forward layers, the full decoder and data loading remain. Pixel reconstruction can reward texture without guaranteeing recognition.',
    '图块配对数降到 1/16 只涉及训练开销的一项。投影、前馈层、完整解码器与数据读取仍在。像素重建可以奖励纹理，却不保证能识别物体。',
  ),
  next: {
    title: 'Emerging Properties in Self-Supervised Vision Transformers',
    url: 'https://arxiv.org/pdf/2104.14294v2',
    guide: 'emerging-properties-self-supervised-vision',
    where: t('DINO, Algorithm 1 and linear evaluation in Table 2', 'DINO 算法 1 与表 2 的线性评测'),
    lesson: t(
      'Match a teacher distribution across views or reconstruct missing pixels from one sparse view. Compare frozen and fine-tuned evaluations separately before judging the learned features.',
      '跨视图匹配教师分布，或从一个稀疏视图重建缺失像素。判断特征前，分别比较冻结评测与微调评测。',
    ),
  },
  checks: [
    [
      t('Why restore positions before reconstructing the image?', '重建前为什么要恢复位置？'),
      t(
        'Visible patches arrive as a subset. The decoder must know which coordinates contain visible evidence and which coordinates require predictions.',
        '可见图块只是一个子集。解码器必须知道哪些坐标有证据，哪些坐标需要预测。',
      ),
    ],
    [
      t('Can the loss above be used with zero masked patches?', '一个图块也不遮时能直接用上式吗？'),
      t(
        'The masked-set mean would divide by zero. The no-mask setting can serve as a cost baseline only in the example below.',
        '掩码集合均值会除以零。下方例子只把无遮盖设置用作计算量基准。',
      ),
    ],
  ],
  locations: t(
    'Figures 1–2, Section 3, Table 3 and the fine-tuning comparison on p. 7.',
    '图 1–2、第 3 节、第 7 页表 3 与微调比较。',
  ),
  model: trace(
    'experiment',
    t('How fast does the encoder’s attention grid shrink?', '编码器注意力网格缩小得多快？'),
    t('Hidden patches', '遮盖图块'),
    t(
      'A 14 × 14 patch grid has 196 sites. Exclude special tokens and count dense patch score entries only. Zero hidden patches gives the full-cost reference.',
      '14 × 14 图块网格有 196 个位置。排除特殊词元，只数稠密图块分数项。零遮盖给出完整计算量基准。',
    ),
    7,
    [0.0, 28.0, 49.0, 70.0, 98.0, 119.0, 140.0, 147.0, 161.0, 175.0, 182.0],
    { label: t('Visible patches', '可见图块'), tex: String.raw`196-@x`, compute: (x) => 196 - x },
    { label: t('Score entries', '分数项数'), tex: String.raw`@a^2`, compute: (_x, a) => a ** 2 },
    {
      label: t('Cost share (%)', '计算占比（%）'),
      tex: String.raw`\frac{100\cdot @b}{196^2}`,
      compute: (_x, _a, b) => (100 * b) / 196 ** 2,
    },
  ),
} satisfies Review;
