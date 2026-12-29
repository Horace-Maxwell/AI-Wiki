import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'simple-framework-contrastive-learning-visual',
  edition: 'ICML, 2020',
  question: t(
    'How can two crops of a photo teach a network without a label?',
    '同一张照片裁两次，没标签怎么教网络？',
  ),
  baseline: t(
    'Make two views of a photo by cropping and changing color. Ask an encoder to recognize these views as a pair among many views from other images. If the only change is cropping, a shortcut such as matching color statistics may solve the task without learning shape.',
    '把同一照片裁剪、变色，得到两个视图。让编码器从许多其他图像的视图中认出这对。如果只裁剪，模型可能靠匹配颜色统计走捷径，无须学习形状。',
  ),
  mechanism: t(
    'For N original images construct 2N views. The encoder produces h and a nonlinear projection head maps h to z. For anchor i the other view j is positive and 2N − 2 views are negatives. Divide cosine similarity s by temperature τ, exclude the anchor itself and take the negative log probability of its partner. Evaluate h after discarding the projection head.',
    '由 N 张原图构造 2N 个视图。编码器产生 h，非线性投影头再映射到 z。锚点 i 的另一个视图 j 是正例，其余 2N − 2 个是负例。余弦相似度 s 除以温度 τ，排除锚点本身，对搭档概率取负对数。评测时去掉投影头，使用 h。',
  ),
  formula: String.raw`\begin{aligned}s_{ik}&=\frac{z_i^\top z_k}{\|z_i\|\|z_k\|}\\\ell_{ij}&=-\log\frac{\exp(s_{ij}/\tau)}{\sum_{k\ne i}^{2N}\exp(s_{ik}/\tau)}\\L&=\frac1{2N}\sum_i\ell_{i,j(i)}\end{aligned}`,
  walk: t(
    'With two originals an anchor has one positive and two negatives. If all scores tie, the partner probability is 1/3 and the loss is about 1.099. Put the positive 0.4 above both negatives at temperature 0.2. Its probability rises to about 0.787.',
    '两张原图时，每个锚点有一个正例、两个负例。若分数都相同，搭档概率为 1/3，损失约 1.099。让正例比两个负例都高 0.4，温度为 0.2，概率升至约 0.787。',
  ),
  experiment: t(
    'Table 6 trains a linear classifier on frozen ImageNet representations. Width changes with the backbone. A separate semi-supervised protocol in Table 7 uses 1% of the labels. At standard ResNet-50 width the top-five accuracy there is 75.5% versus 48.4% for the supervised baseline.',
    '表 6 在冻结的 ImageNet 表示上训练线性分类器，主干宽度有所变化。表 7 另有只用 1% 标签的半监督方案。标准宽度 ResNet-50 在该设置下前五准确率为 75.5%，监督基线为 48.4%。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does widening the frozen encoder change linear accuracy?',
      '冻结编码器变宽，线性分类准确率变多少？',
    ),
    metric: t('ImageNet top-one accuracy', 'ImageNet 首选准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('ResNet-50', 'ResNet-50'), 69.3],
      [t('ResNet-50 2×', 'ResNet-50 2×'), 74.2],
      [t('ResNet-50 4×', 'ResNet-50 4×'), 76.5],
    ],
    pair: [0, 2],
    at: t(
      'Table 6, SimCLR rows, linear evaluation, top-one column',
      '表 6，SimCLR 各行，线性评测首选列',
    ),
  },
  interpretation: t(
    'The widest model gains 7.2 points over standard width. The listed parameter counts rise from 24 million to 375 million. The highest accuracy has a substantial capacity cost.',
    '最宽模型比标准宽度高 7.2 个百分点。所列参数量从 2,400 万升到 3.75 亿。最高准确率伴随显著的容量开销。',
  ),
  caveat: t(
    'Different original photos can depict the same category yet serve as negatives. Augmentations can erase the object. Large batches change both the number of comparisons and optimization, making a compute-matched check useful.',
    '不同原图可能拍的是同类物体，却互作负例。增强还可能裁掉物体。大批量同时改变比较次数和优化，值得在相同计算预算下复查。',
  ),
  next: {
    title: 'Emerging Properties in Self-Supervised Vision Transformers',
    url: 'https://arxiv.org/pdf/2104.14294v2',
    guide: 'emerging-properties-self-supervised-vision',
    where: t('DINO, Algorithm 1 and Table 2', 'DINO 的算法 1 与表 2'),
    lesson: t(
      'DINO also makes different views agree. It predicts a slowly updated teacher distribution without explicitly comparing each anchor against all the other images as negatives.',
      'DINO 也要求不同视图一致。它预测缓慢更新的教师分布，无须显式地让每个锚点与所有其他图像负例对比。',
    ),
  },
  checks: [
    [
      t('Why is the positive still in the denominator?', '为什么分母中还要保留正例？'),
      t(
        'The denominator normalizes over every eligible partner. Removing the positive would turn its fraction into odds against the negatives.',
        '分母对所有可能搭档归一化。去掉正例，分数就变成相对负例的赔率。',
      ),
    ],
    [
      t(
        'What does lower temperature do if a negative currently ranks first?',
        '若负例排第一，降低温度会怎样？',
      ),
      t(
        'It concentrates probability on the wrong partner, increasing the loss. Sharpening rewards an already correct ordering and punishes the reverse.',
        '概率会集中到错误搭档，损失增大。锐化奖励已有的正确排序，也惩罚反向排序。',
      ),
    ],
  ],
  locations: t(
    'Section 2, Algorithm 1, the projection analysis in Section 4.2 and Tables 6–7 on p. 7.',
    '第 2 节、算法 1、第 4.2 节投影分析与第 7 页表 6–7。',
  ),
  model: trace(
    'experiment',
    t('How much closer must a positive be?', '正例得更近多少？'),
    t('Positive similarity', '正例相似度'),
    t(
      'One positive competes with two negatives of cosine similarity zero. Fix temperature at 0.2 and vary the positive similarity. Read loss in nats.',
      '一个正例面对两个余弦相似度为零的负例。温度固定 0.2，调正例相似度。损失以纳特计。',
    ),
    7,
    [-1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    {
      label: t('Positive weight', '正例权重'),
      tex: String.raw`\exp(@x/0.2)`,
      compute: (x) => Math.exp(x / 0.2),
    },
    {
      label: t('Partner probability', '搭档概率'),
      tex: String.raw`\frac{@a}{@a+2}`,
      compute: (_x, a) => a / (a + 2),
    },
    { label: t('Loss', '损失'), tex: String.raw`-\ln(@b)`, compute: (_x, _a, b) => -Math.log(b) },
  ),
} satisfies Review;
