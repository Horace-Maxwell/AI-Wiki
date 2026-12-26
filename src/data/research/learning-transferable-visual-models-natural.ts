import { t, type Review } from './review';

export default {
  id: 'learning-transferable-visual-models-natural',
  edition: 'ICML 2021 · PMLR 139',
  question: t(
    'Can you teach a classifier a new label by writing a sentence?',
    '给分类器写一句话，就能让它认一个新类别吗？',
  ),
  baseline: t(
    'Show an ordinary closed-set image classifier a puffin. If its menu has only gull and duck, neither button gives the answer we want. CLIP changes how we build that menu. Each candidate name becomes text, such as “a photo of a puffin”. The image and all candidate texts get vectors of the same length.',
    '给一个只能在固定选项里作答的图像分类器看海鹦。菜单里如果只有海鸥和鸭子，按哪个都不对。CLIP 改变了制作菜单的办法。把每个候选写成一句话，比如“一张海鹦的照片”，再把照片和各句文字变成同样长的向量。',
  ),
  mechanism: t(
    'During training a batch contains N matched pairs. Normalize image vectors u and text vectors v to length one. Compare all N² combinations, scaling their dot products by a positive learned factor. In row i, ask which caption belongs with image i. In column i, ask which image matches caption i. Average both cross-entropies. These two searches share the same table of scores.',
    '训练时，一批里有 N 对配好的图文。把图像向量 u 和文字向量 v 的长度都缩放为 1。算出所有 N² 种组合的点积，再乘一个学来的正数。在第 i 行找第 i 张图的说明，在第 i 列找第 i 段说明对应的图。两次查找用同一张分数表，最后把两个方向的交叉熵取平均。',
  ),
  formula: String.raw`s_{ij}=e^t u_i^\top v_j,\qquad p(j\mid i)=\frac{e^{s_{ij}}}{\sum_k e^{s_{ik}}}`,
  walk: t(
    'Take a row with scores 2 and 0. The first caption gets 1/(1 + e⁻²) ≈ 88.1%. Add another caption scoring 2. The very same image now gives the first caption 1/(2 + e⁻²) ≈ 46.8%. The model weights never changed. Only the list of options changed.',
    '看一行分数 2、0。第一句的概率是 1/(1 + e⁻²) ≈ 88.1%。再添一个得分也是 2 的选项，同一张图片给第一句的概率就变成 1/(2 + e⁻²) ≈ 46.8%。模型权重没动，只换了选项。',
  ),
  experiment: t(
    'The authors assembled WIT, about 400 million web image–text pairs. Their largest vision Transformer took 12 days on 256 V100 GPUs. They also ran an extra epoch at 336 pixels. Their default reported CLIP model was ViT-L/14@336px. For the ImageNet zero-shot evaluation they constructed a classifier from descriptions of the categories, without fitting it on the 1.28 million labeled training examples.',
    '作者收集了约 4 亿对网络图文，组成 WIT。最大的视觉 Transformer 在 256 张 V100 上训练了 12 天，还在 336 像素分辨率上多训了一轮。论文默认报告的 CLIP 模型是 ViT-L/14@336px。做 ImageNet 零样本评测时，分类器来自类别描述，没有用那 128 万张带标签的训练图来拟合分类器。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Two ways to learn from captions', '用图文学习的两种做法'),
    metric: t('Zero-shot ImageNet accuracy', 'ImageNet 零样本准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Visual N-Grams', 'Visual N-Grams'), 11.5],
      [t('CLIP', 'CLIP'), 76.2],
    ],
    pair: [0, 1],
    at: t(
      'Table 1, ImageNet column. Both methods transfer without fitting to ImageNet training labels.',
      '表 1，ImageNet 列。两种方法都没有用 ImageNet 的训练标签来拟合分类器。',
    ),
  },
  interpretation: t(
    'The 64.7-point gap includes differences in model, data and compute. Figure 4 changes the baseline to a supervised linear classifier on ResNet-50 features. CLIP leads on 16 of 27 tasks. Its lead on Kinetics-700 is 14.5 points and its deficit on EuroSAT is 37.1. The reference system and task matter as much as the headline.',
    '64.7 个百分点的差距里混着模型、数据和算力的不同。图 4 的对手换成了用 ResNet-50 特征训练的有监督线性分类器。CLIP 在 27 项任务中的 16 项领先。在 Kinetics-700 上领先 14.5 个百分点，在 EuroSAT 上落后 37.1 个百分点。看成绩时，先问跟谁比、比哪一项。',
  ),
  caveat: t(
    'Two photographs in a batch may both fit one caption. Treating every off-diagonal pair as a negative can penalize a correct semantic match. At evaluation time, changing the prompt or adding a near-synonym can split probability. Report the exact templates and candidate set along with accuracy.',
    '同批两张照片可能都符合一句说明。把所有非对角配对都当反例，可能罚到语义上正确的匹配。评测时，换个句式或加个近义词也能分走概率。报告准确率时应写出提示模板和候选集合。',
  ),
  next: {
    title: 'LiT · Zhai et al. (2022)',
    url: 'https://arxiv.org/abs/2111.07991v3',
    where: t('Section 3.3 and Figure 2, PDF pp. 3–4', '第 3.3 节与图 2，PDF 第 3–4 页'),
    lesson: t(
      'LiT asks which encoder needs to move. Its Lu condition fixes the pretrained image encoder and trains a fresh text encoder to match it. Start by identifying which weights can receive updates.',
      'LiT 追问哪个编码器需要动。Lu 条件固定预训练图像编码器，让从头训练的文本编码器对齐它。先在图里找出哪些权重还能更新。',
    ),
  },
  checks: [
    [
      t(
        'If a whole batch has three pairs and every score ties, what is the loss?',
        '一批有三对图文，分数全相同，损失是多少？',
      ),
      t(
        'In each direction the assigned probability is 1/3, giving ln 3 ≈ 1.099 nats. Averaging the two directions gives the same value.',
        '两个方向的正确概率都是 1/3，损失是 ln 3 ≈ 1.099 纳特。两者取平均，结果不变。',
      ),
    ],
    [
      t('Does zero-shot rule out having seen a puffin before?', '零样本能保证它从没见过海鹦吗？'),
      t(
        'No. It describes how the downstream classifier was constructed. Web pretraining could have included images, names or captions about puffins. Establishing absence would require a separate data audit.',
        '不能。零样本描述的是下游分类器的构造过程。网络预训练里可能出现过海鹦的照片、名字或说明。要证明没见过，得另做数据审查。',
      ),
    ],
  ],
  locations: t(
    'PMLR version, Figures 1, 3 and 4, §§2.1–2.4, §§3.1–3.2 and Table 1, PDF pp. 2–5.',
    'PMLR 版本，图 1、3、4，第 2.1–2.4、3.1–3.2 节及表 1，PDF 第 2–5 页。',
  ),
} satisfies Review;
