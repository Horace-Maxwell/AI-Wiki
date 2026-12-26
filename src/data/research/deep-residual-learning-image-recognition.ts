import { t, type Review } from './review';

export default {
  id: 'deep-residual-learning-image-recognition',
  edition: 'CVPR 2016 · pp. 770–778',
  question: t(
    'Can adding layers make the training error worse?',
    '多加几层，训练误差反而会变大吗？',
  ),
  baseline: t(
    'Imagine copying a good 18-layer classifier and inserting layers that return exactly what they receive. The larger model could in principle match the old one. But the plain 34-layer network in Figure 4 makes more mistakes even on training examples. That points to difficulty finding a good solution. A wider gap between train and test errors would be a different clue.',
    '复制一个表现不错的 18 层分类器，新加的层原样送出输入。原则上，大模型至少可以持平。可是图 4 中普通的 34 层网络连训练样本也错得更多。这提示我们，找到好解本身有困难。训练和测试之间的差距变大则是另一条线索。',
  ),
  mechanism: t(
    'Let a branch learn the correction F that the input needs. A shortcut carries x to an addition. With matching shapes it needs no parameters. The original block then applies ReLU. In a wider stage, option A downsamples by striding and pads channels with zeros. A learned projection is another choice.',
    '让分支 F 学习输入需要改多少。捷径把 x 直接送去相加，形状一致时不需要参数。原版在相加后还做一次 ReLU。进入更宽的阶段时，方案 A 用步幅下采样，再给多出的通道补零。也可以另学一个投影。',
  ),
  formula: String.raw`y=\operatorname{ReLU}(x+F(x)),\qquad \frac{\partial y}{\partial x}=D_{\rm active}(I+J_F)`,
  walk: t(
    'J is the derivative matrix of the learned branch. D keeps rows where the sum is positive and drops negative ones. Away from zero, even J = 0 leaves a route for a gradient through active units. Try F = 0 on [−2, 3]. The output is [0, 3]. The shortcut copies both inputs, but the whole block clips the first.',
    'J 是分支的导数矩阵。D 保留相加后为正的行，把为负的行清零。避开零点，即使 J = 0，激活的单元仍有一条传梯度的路。令 F = 0，输入 [−2, 3]，输出是 [0, 3]。捷径复制了两个数，整个块却截掉了第一个。',
  ),
  experiment: t(
    'ImageNet supplies 1.28 million training images and 50,000 for validation. The authors used random 224 × 224 crops and SGD with batches of 256, momentum 0.9 and weight decay 0.0001. The rate began at 0.1 and fell tenfold on plateaus, with up to 600,000 updates. Table 2 uses ten crops per image and counts wrong first guesses. The 34-layer architectures have about 3.6 billion operations in the paper’s count. This comparison reports no matched wall time.',
    'ImageNet 提供 128 万张训练图片和 50,000 张验证图片。作者随机裁出 224 × 224 区域，以每批 256 张做 SGD，动量 0.9，权重衰减 0.0001。学习率从 0.1 开始，停滞时降为十分之一，最多更新 600,000 步。表 2 每张图取十个裁剪，统计首选类别猜错的比例。按论文的计算口径，34 层结构约需 36 亿次运算。这里没有同条件的实际耗时对照。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Keep the depth fixed first', '先把层数固定住'),
    metric: t('Top-1 error', '首选分类错误率'),
    unit: '%',
    direction: 'lower',
    precision: 2,
    rows: [
      [t('18 plain', '18 层普通'), 27.94],
      [t('18 residual', '18 层残差'), 27.88],
      [t('34 plain', '34 层普通'), 28.54],
      [t('34 residual', '34 层残差'), 25.03],
    ],
    pair: [2, 3],
    at: t(
      'Table 2, ImageNet validation, ten crops. Identity shortcuts with option A add no learned weights.',
      '表 2，ImageNet 验证集，十裁剪。方案 A 的恒等捷径不增加可学习权重。',
    ),
  },
  interpretation: t(
    'At 34 layers, the shortcut lowers error by 3.51 percentage points. At 18 it lowers error by just 0.06 points. Subtract the two changes and you get 3.45 points. Depth changes what the shortcut buys in this experiment. The table gives no uncertainty interval for that difference.',
    '34 层时，捷径降低 3.51 个百分点。18 层时只降低 0.06 个百分点。两个改变量相减是 3.45 个百分点。这次实验中，捷径的收益随深度而变。表中没有给这个差值的不确定区间。',
  ),
  caveat: t(
    'On CIFAR-10 the 1,202-layer model reached very low training error but 7.93% test error. The best listed 110-layer result was 6.43%. Easier optimization can still leave a generalization problem.',
    '在 CIFAR-10 上，1,202 层模型的训练误差很低，测试错误率却是 7.93%。表中 110 层模型的最好结果是 6.43%。优化变容易以后，泛化仍可能出问题。',
  ),
  next: {
    title: 'Identity Mappings in Deep Residual Networks · He et al. (2016)',
    url: 'https://arxiv.org/pdf/1603.05027v3',
    where: t('Figure 4 and Section 4.1', '图 4 与第 4.1 节'),
    lesson: t(
      'Move normalization and activation before the weight layers. Trace from one sum to the next. The direct path in the full pre-activation block no longer crosses the final ReLU.',
      '把归一化和激活移到权重层前面。从一次加法跟到下一次，完全预激活块的直通路径不再穿过末尾的 ReLU。',
    ),
  },
  checks: [
    [
      t('Why compare two 34-layer entries first?', '为什么先比较两行 34 层？'),
      t(
        'Switching both depth and shortcut changes two factors. Matching depth and holding the number of parameters fixed targets the shortcut more directly.',
        '同时换深度和捷径会改变两个因素。固定层数和参数量，才能更直接地看捷径。',
      ),
    ],
    [
      t('Can a residual block still lose the gradient?', '有捷径，梯度还会消失吗？'),
      t(
        'Yes. The ReLU can turn a coordinate off. Even in an active region a scalar branch derivative of −1 cancels the direct derivative of 1.',
        '会。ReLU 可以关掉一个分量。即使处于激活区，标量分支的导数若为 −1，也会抵消直通路径的导数 1。',
      ),
    ],
  ],
  locations: t(
    'Equations 1–2, Sections 3.2–3.4 and 4.1–4.2, Figure 4 and Tables 1, 2 and 6 (PDF pp. 3–5 and 7–8).',
    '式 1–2、第 3.2–3.4、4.1–4.2 节，图 4、表 1、2、6（PDF 第 3–5、7–8 页）。',
  ),
} satisfies Review;
