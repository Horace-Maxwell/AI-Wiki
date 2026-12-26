import { t, type Review } from './review';

export default {
  id: 'image-worth-16x16-words',
  edition: 'ICLR 2021 · arXiv 2010.11929v2',
  question: t(
    'What does an image lose when we turn it into a sentence of squares?',
    '把照片切成一串方块，会丢掉什么？',
  ),
  baseline: t(
    'A convolution starts with nearby pixels and applies a shared filter wherever it moves. A Transformer accepts a list. If the list gets shuffled in the mail, how could it tell whether a dog’s ears sit above its nose?',
    '卷积从邻近像素入手，一组滤镜滑到哪里就用在哪里。Transformer 接到的是一列输入。如果路上把它们打乱，它怎么知道狗耳朵在鼻子上方？',
  ),
  mechanism: t(
    'ViT flattens each non-overlapping patch in a fixed pixel order and projects it with the same learned matrix E. Within a patch, pixel order still matters. Across patches, add a learned position vector to each projected row. Prepend a trainable class token. Its final state feeds a classifier. The encoder can mix information across the entire image in the first layer.',
    'ViT 把互不重叠的图块按固定顺序拉成一行，再乘同一个学来的矩阵 E。块内像素仍有顺序。要标明块与块的位置，给每行再加一个学来的位置向量。最前面插入可训练的分类词元，最后把它的状态送入分类器。第一层编码器就能混合整张图的信息。',
  ),
  formula: String.raw`N=HW/P^2,\quad z_i=x_i E+p_i,\quad E\in\mathbb R^{(P^2C)\times D}`,
  walk: t(
    'Take an H × W image with C channels. For 224 × 224 RGB and patch side P = 16, each xᵢ holds 768 values and N = 196. Add the class token for 197 rows of width D. A dense attention head scores 197² = 38,809 pairs. With side 8 the count becomes 785² = 616,225. Halving a side nearly multiplies this particular cost by sixteen.',
    '照片高 H、宽 W，有 C 个通道。224 × 224 的彩色图有红绿蓝三通道，块边长 P = 16 时，每行 xᵢ 有 768 个数，共 196 块。加上分类词元得到 197 行，每行宽 D。一个稠密注意力头算 197² = 38,809 对分数。边长换成 8，就有 785² = 616,225 对。边长减半，这一项工作量接近原来的十六倍。',
  ),
  experiment: t(
    'Table 2 reports ImageNet classification after fine-tuning. ViT-L/16 used 512-pixel inputs at this stage and ViT-H/14 used 518. The ViT numbers average three fine-tuning runs. Pretraining on JFT cost 0.68k TPUv3 core-days for L/16 and 2.5k for H/14. BiT-L used 9.9k. The paper separates this pretraining cost from transfer to the target task.',
    '表 2 比较微调后的 ImageNet 分类准确率。微调时 ViT-L/16 用 512 像素，ViT-H/14 用 518 像素。ViT 的数值是三次微调的平均。用 JFT 做预训练，L/16 消耗 0.68 千 TPUv3 核天，H/14 消耗 2.5 千核天，BiT-L 用了 9.9 千核天。这一栏只计预训练，另有迁移到目标任务的开销。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Same classifier task, different pretraining', '同一项分类任务，预训练有何不同？'),
    metric: t('ImageNet accuracy', 'ImageNet 准确率'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('L/16 · I21k', 'L/16 · I21k'), 85.3],
      [t('BiT-L · JFT', 'BiT-L · JFT'), 87.54],
      [t('L/16 · JFT', 'L/16 · JFT'), 87.76],
      [t('H/14 · JFT', 'H/14 · JFT'), 88.55],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, ImageNet row. I21k means ImageNet-21k. JFT is the authors’ in-house JFT-300M.',
      '表 2，ImageNet 行。I21k 指 ImageNet-21k，JFT 指作者使用的内部数据集 JFT-300M。',
    ),
  },
  interpretation: t(
    'Keep L/16 fixed and the gap is 2.46 percentage points. Compare H/14 with BiT-L on JFT and it becomes 1.01 points. The former changes training data and budget. The latter changes the network and recipe. Neither isolates the value of attention by itself.',
    '固定 L/16 时，两种预训练结果差 2.46 个百分点。都用 JFT，比较 H/14 和 BiT-L，差距变成 1.01 个百分点。前者换了数据和预算，后者换了网络和训练方法。两项比较都无法单独量出注意力的功劳。',
  ),
  caveat: t(
    'On smaller training sets the built-in locality of a convolution can help. Figure 3 shows how the ordering shifts with data scale. A class token provides one prediction per image. A segmentation task would need a way to retain or recover spatially resolved outputs.',
    '训练集较小时，卷积自带的局部结构可能占优。图 3 给出了不同数据规模下的排序变化。分类词元给一张图一个判断。做分割还得保留或恢复每个位置的输出。',
  ),
  next: {
    title: 'DeiT · Touvron et al. (2021)',
    url: 'https://proceedings.mlr.press/v139/touvron21a/touvron21a.pdf',
    where: t('Abstract and “Distillation token”, PDF p. 4', '摘要与 PDF 第 4 页的蒸馏词元小节'),
    lesson: t(
      'DeiT tests what a stronger ImageNet-only training recipe can do. A second token receives supervision from a teacher’s prediction. Compare its training signal with the class label used for the first token.',
      'DeiT 研究只用 ImageNet，改进训练方法能做到哪一步。它用老师的预测来监督第二个词元。对照第一个词元收到的分类标签，看看两种信号差在哪。',
    ),
  },
  checks: [
    [
      t(
        'If patch vectors move together with their positions, must the class prediction change?',
        '图块如果连同各自的位置向量一起换位，分类结果一定会变吗？',
      ),
      t(
        'In the basic encoder at evaluation time, shuffling whole embedded patch rows merely permutes those outputs. The class row stays fixed. To change which content goes where, shuffle the patches before adding the position vectors.',
        '对基础编码器做推理时，整个嵌入行一起移动，只会相应重排各个图块行。分类行保持原样。要改变内容和位置的配对，应先打乱图块，再加位置向量。',
      ),
    ],
    [
      t(
        'What if we fine-tune at 384 × 384 with P = 16?',
        '用 384 × 384、P = 16 微调，会变成几行？',
      ),
      t(
        'There are 24 × 24 = 576 patches plus one class row. The paper interpolates the spatial position embeddings on a two-dimensional grid. The projection still takes 768 RGB values per patch.',
        '24 × 24 = 576 块，另加一行分类词元。论文在二维网格上插值位置向量，投影层仍然每块接收 768 个 RGB 数值。',
      ),
    ],
  ],
  locations: t(
    'Figure 1, Eq. 1, §§3.1–3.2, §§4.1–4.3, Table 2 and Figure 3. PDF pp. 3–7.',
    '图 1、式 1、第 3.1–3.2、4.1–4.3 节、表 2 与图 3。PDF 第 3–7 页。',
  ),
} satisfies Review;
