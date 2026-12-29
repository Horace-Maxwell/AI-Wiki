import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'imagenet',
  edition: 'CVPR, 2009',
  fullText: 'https://vision.stanford.edu/pdf/ImageNet_CVPR2009.pdf',
  question: t(
    'If a million photos have labels, how many different things do they show?',
    '一百万张带标签的照片，究竟能展示多少种东西？',
  ),
  baseline: t(
    'Ten thousand pictures of one breed of dog help study variation within that breed. The same budget spread across breeds teaches a different distinction. ImageNet made the organization of categories part of the data problem by connecting photographs to WordNet concepts.',
    '一万张同一犬种的照片可以研究品种内部变化。同样的预算分给多个犬种，可以学习另一种区别。ImageNet 将照片连接到 WordNet 的概念，把类别组织也纳入数据问题。',
  ),
  mechanism: t(
    'A synset is a group of words for one sense. Follow a branch from a broad concept to a specific one. Retrieve candidate images, ask annotators if the concept is present and gather enough agreement to accept a label. To audit a collection, distinguish the precision of a typical category from that of a typical image. Let nᵢ be audited labels and cᵢ correct labels in category i.',
    '同义词集是一组表达同一词义的词。沿树枝可从宽泛概念走向具体概念。先检索候选图片，让标注者判断概念是否出现，再收集足够的一致意见接纳标签。审核时要分清典型类别与典型图片的标注精确率。第 i 类受审标签数为 nᵢ，正确数为 cᵢ。',
  ),
  formula: String.raw`\begin{aligned}p_i&=c_i/n_i,\quad n_i>0\\p_{\rm macro}&=\frac1K\sum_{i=1}^K p_i\\p_{\rm pooled}&=\frac{\sum_i c_i}{\sum_i n_i}\end{aligned}`,
  walk: t(
    'Suppose one class has 90 correct labels in 100 and another has 5 in 10. Giving each class equal weight yields 70% precision. Pooling the images gives 95/110, about 86.36%. The smaller class has more influence in the first calculation.',
    '假设一类 100 个标签对 90 个，另一类 10 个对 5 个。类别等权的精确率为 70%。合并图片则为 95/110，约 86.36%。小类在第一种算法中影响更大。',
  ),
  experiment: t(
    'The 2009 snapshot reports 3.2 million images across 5,247 synsets in 12 subtrees. Figure 4’s quality check sampled 80 synsets at different depths in the mammal and vehicle branches. The reported mean precision was 99.7% for that check.',
    '2009 年的快照在 12 棵子树的 5,247 个同义词集中收录 320 万张图。图 4 的质量检查在哺乳动物和交通工具两支的不同深度抽取 80 个同义词集。这次检查报告平均精确率为 99.7%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How densely were different branches populated?', '各分支平均收了多少图片？'),
    metric: t('Mean images per synset', '每个同义词集平均图片数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Geological formation', '地貌'), 436.0],
      [t('Vehicle', '交通工具'), 610.0],
      [t('Mammal', '哺乳动物'), 737.0],
      [t('Bird', '鸟类'), 809.0],
    ],
    pair: [0, 3],
    at: t(
      'Figure 2, selected subtrees in the 2009 snapshot, rounded means',
      '图 2，2009 年快照部分子树，均值取整',
    ),
  },
  interpretation: t(
    'The bird branch averages 373 more images per concept than the geological branch. A branch mean hides a long tail. The paper reports that about 20% of synsets have very few images.',
    '鸟类每个概念平均比地貌多 373 张图片。分支均值隐藏了长尾。论文报告约 20% 的同义词集只有很少图片。',
  ),
  caveat: t(
    'An accepted image label need not delimit a bounding box or list every visible object. The two-branch audit does not establish identical precision elsewhere. Search results also shape which examples are available to label.',
    '被接纳的图像标签未必标出边界框或列出全部可见物体。两支的抽查无法确定其他分支精度相同。检索结果也影响有哪些例子可供标注。',
  ),
  next: {
    title: 'ImageNet Classification with Deep Convolutional Neural Networks',
    url: 'https://proceedings.neurips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf',
    guide: 'imagenet-classification-deep-convolutional-neural',
    where: t('AlexNet, dataset description and Table 1', 'AlexNet，数据集说明与表 1'),
    lesson: t(
      'Follow the transition from a hierarchical collection to a particular classification challenge. The training split, class list and prediction metric must be specified anew.',
      '观察从层级式图像集合到具体分类竞赛的变化。训练划分、类别表与预测指标都需要重新说明。',
    ),
  },
  checks: [
    [
      t(
        'Is annotation precision the accuracy of a trained network?',
        '标注精确率就是训练出的网络准确率吗？',
      ),
      t(
        'One checks existing labels against human judgments. The other checks predicted labels on a specified evaluation split.',
        '前者对照人工判断检查现有标签，后者在指定评测划分上检查预测标签。',
      ),
    ],
    [
      t(
        'If a large class doubles while keeping the same error rate, which average stays fixed?',
        '大类规模翻倍而错误率不变，哪个均值不变？',
      ),
      t(
        'The equally weighted class mean stays fixed. The pooled score shifts toward the enlarged class unless the two rates already agree.',
        '类别等权均值不变。除非两类比率本来相同，汇总分数就会向扩大后的类别靠近。',
      ),
    ],
  ],
  locations: t(
    'Abstract, Figures 2 and 4, Sections 2.1 and 3.2 on scale and annotation.',
    '摘要、图 2 和图 4，以及讨论规模与标注的第 2.1、3.2 节。',
  ),
  model: trace(
    'system',
    t(
      'Can the pooled score rise without improving either class?',
      '两类各自表现不变，汇总分数也能升吗？',
    ),
    t('Larger class size', '大类样本量'),
    t(
      'The small class has 5 correct labels out of 10. The other stays at 90% correct. Vary its sample size in multiples of ten. The class mean stays at 70%.',
      '小类 10 个标签对 5 个。另一类保持 90% 正确，样本量按十的倍数变化。类别均值保持 70%。',
    ),
    7,
    [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 80.0, 100.0, 150.0, 200.0],
    {
      label: t('Correct in larger class', '大类正确数'),
      tex: String.raw`0.9\cdot @x`,
      compute: (x) => 0.9 * x,
    },
    {
      label: t('All correct labels', '总正确数'),
      tex: String.raw`@a+5`,
      compute: (_x, a) => a + 5,
    },
    {
      label: t('Pooled precision (%)', '汇总精确率（%）'),
      tex: String.raw`\frac{100\cdot @b}{@x+10}`,
      compute: (x, _a, b) => (100 * b) / (x + 10),
    },
  ),
} satisfies Review;
