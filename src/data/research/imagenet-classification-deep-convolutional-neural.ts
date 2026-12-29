import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'imagenet-classification-deep-convolutional-neural',
  edition: 'NeurIPS 2012',
  question: t(
    'Can a classifier miss its first guess and still get full credit?',
    '分类器第一名猜错也能得满分吗？',
  ),
  baseline: t(
    'With a thousand plausible class names, a dog breed might rank second behind a similar breed. ImageNet’s top-five metric accepts that answer. The 2012 result is easier to understand once we separate the network, how many networks voted and what counted as correct.',
    '有一千种候选类别时，某个犬种可能排第二，第一是很像的品种。ImageNet 前五指标会接受这个答案。要读懂 2012 年的结果，需要分清网络结构、参与投票的网络数和判对标准。',
  ),
  mechanism: t(
    'Five convolutional layers extract progressively larger patterns. Rectified linear units pass positive activations and suppress negative ones. Pooling reduces resolution and three fully connected layers lead to class scores. Crop augmentation and dropout counter overfitting. For distinct scores z, the true label y ranks one plus the number of higher scores. Softmax preserves this ordering.',
    '五个卷积层逐渐提取更大范围的模式。整流线性单元保留正激活，抑制负激活。池化缩小分辨率，三个全连接层输出类别分数。裁剪增强和随机失活抑制过拟合。若各分数 z 不同，真实类别 y 的名次等于更高分数的个数加一。softmax 保留这个次序。',
  ),
  formula: String.raw`\begin{aligned}h&=\max(0,W*x+b),\quad p_i=\frac{e^{z_i}}{\sum_j e^{z_j}}\\r_y&=1+\sum_{i\ne y}\mathbf1[z_i>z_y]\\e_k&=\mathbf1[r_y>k]\end{aligned}`,
  walk: t(
    'If three labels outrank the correct one, its rank is 4. Top-one error for that image is 1 and top-five error is 0. If the correct label falls to rank 6, both errors are 1. A data-set error rate averages these indicators over images.',
    '若有三个标签分数更高，正确标签排第 4。该图首选错误为 1，前五错误为 0。若正确标签降到第 6，两项都为 1。数据集错误率对各图的指示量取平均。',
  ),
  experiment: t(
    'Training on 1.2 million images took five to six days on two GTX 580 GPUs. Figure 1’s sixfold speed comparison concerns reaching 25% training error on CIFAR-10 with ReLU versus tanh. Table 2 separately gives 2012 ImageNet validation top-five error of 18.2% for one CNN and 16.4% for five.',
    '用 120 万张图片在两张 GTX 580 显卡上训练耗时五到六天。图 1 的六倍速度比较是 ReLU 与 tanh 在 CIFAR-10 上达到 25% 训练错误率所需的时间。另看表 2，2012 年 ImageNet 验证集前五错误率，单个卷积网络为 18.2%，五个为 16.4%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What do the official test columns show?', '正式测试列显示了什么？'),
    metric: t('ILSVRC 2012 top-five test error', 'ILSVRC 2012 测试前五错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('SIFT + FVs', 'SIFT + FVs'), 26.2],
      [t('5 CNNs', '5 个卷积网络'), 16.4],
      [t('7 CNNs*', '7 个卷积网络*'), 15.3],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, test column only. The asterisk includes models pretrained on extra images.',
      '表 2，只取测试列。星号表示包含用额外图片预训练的模型。',
    ),
  },
  interpretation: t(
    'The five-network ensemble improves on the runner-up by 9.8 points. The final 1.1-point improvement includes extra pretraining and two more networks. The missing single-model test cell is not interchangeable with its validation score.',
    '五网络集成比第二名好 9.8 个百分点。最后 1.1 个点的改善包含额外预训练和两个新增网络。单模型缺失的测试值不能用验证值替代。',
  ),
  caveat: t(
    'Top-five error does not reveal whether scores are calibrated or which classes fail. The paper changes data, computation and training choices together, so the challenge result alone cannot tell us the effect of one component.',
    '前五错误率无法说明分数是否校准或哪些类失败。论文同时改变数据、算力与训练选择，因此单看竞赛结果无法判断某个组件的效果。',
  ),
  next: {
    title: 'Very Deep Convolutional Networks for Large-Scale Image Recognition',
    url: 'https://www.robots.ox.ac.uk/~vgg/publications/2015/Simonyan15/simonyan15.pdf',
    guide: 'very-deep-convolutional-networks-large',
    where: t('VGG, Section 4.1 and Table 3', 'VGG 第 4.1 节与表 3'),
    lesson: t(
      'The later experiment controls image scale and studies increasing depth with smaller filters. Match the split and top-k definition before comparing the networks.',
      '后续实验控制图像尺度，用更小的卷积核研究增加深度的影响。比较网络前，先对齐数据划分和前 k 名的定义。',
    ),
  },
  checks: [
    [
      t(
        'If every score doubles without changing the order, what happens to top-five error?',
        '若每项分数翻倍且次序不变，前五错误率怎样变化？',
      ),
      t(
        'The rank stays fixed. The softmax confidence can change even though the top-five indicator does not.',
        '名次不变。即便前五指示量没变，softmax 置信度仍可能变化。',
      ),
    ],
    [
      t(
        'Does the 15.3% row describe a single forward pass of one network?',
        '15.3% 那行描述单网络一次前向吗？',
      ),
      t(
        'It aggregates seven networks, including models trained with extra images. Compare its inference budget with the intended use.',
        '它汇总七个网络，还含用额外图片训练的模型。要结合实际用途比较推理预算。',
      ),
    ],
  ],
  locations: t(
    'Figure 1 on p. 3, Sections 3–5 and Tables 1–2 on p. 7.',
    '第 3 页图 1、第 3–5 节与第 7 页表 1–2。',
  ),
  model: trace(
    'experiment',
    t('At which rank does the top-five decision flip?', '排到第几名前五判断才会改变？'),
    t('Higher scores', '更高分数个数'),
    t(
      'No ties. Move the number of competitors above the correct label. Watch whether the required minimum list size exceeds the allowance of five.',
      '没有并列。改变排在正确类别前的竞争者数。观察至少需要的名单长度是否超过五个名额。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('True rank', '真实类别名次'), tex: String.raw`@x+1`, compute: (x) => x + 1 },
    { label: t('Spare slots', '剩余名额'), tex: String.raw`5-@a`, compute: (_x, a) => 5 - a },
    {
      label: t('Top-five error', '前五错误'),
      tex: String.raw`\mathbf1[@b<0]`,
      compute: (_x, _a, b) => (b < 0 ? 1 : 0),
    },
  ),
} satisfies Review;
