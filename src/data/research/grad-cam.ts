import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'grad-cam',
  edition: 'IJCV, 2019 · arXiv 1610.02391v4',
  fullText: 'https://arxiv.org/pdf/1610.02391v4',
  question: t(
    'If two classes share a picture, can we ask for two different heat maps?',
    '同一张图里有两类物体，能分别要两张热图吗？',
  ),
  baseline: t(
    'A photo shows a bicycle beside a dog. A generic edge map outlines both. To ask what supports the bicycle score, Grad-CAM uses derivatives of that particular score. Switching the selected class changes which feature channels carry weight, even though the image is identical.',
    '照片里自行车旁有一只狗。普通边缘图会把两者都勾出来。要问什么支持自行车得分，Grad-CAM 使用该类别分数的导数。换一个目标类别，图像不变，各特征通道获得的权重却会变。',
  ),
  mechanism: t(
    'Choose convolutional maps A with Z spatial sites each. Backpropagate the target score y before softmax. Average its gradients spatially to get one weight α per channel k. Form the weighted sum at each pixel of the feature grid. Rectification retains positive support. Upsampling maps the coarse result back onto the image.',
    '选取卷积特征图 A，每张有 Z 个空间位置。从 softmax 前的目标分数 y 反传。对梯度取空间均值，每通道 k 得一个权重 α。逐个特征位置作加权和，再经整流保留正向支持。上采样将粗图映回原图。',
  ),
  formula: String.raw`\begin{aligned}\alpha_k^c&=\frac1Z\sum_{i,j}\frac{\partial y^c}{\partial A^k_{ij}}\\L^c_{ij}&=\max\!\left(0,\sum_k\alpha_k^c A^k_{ij}\right)\end{aligned}`,
  walk: t(
    'For one channel with gradients 0, 1, 1 and 2, the weight is 1. At one site its activation is 3. A second channel with weight −0.5 and activation 4 subtracts 2. The heat value is 1. Doubling that second activation brings the value to zero.',
    '某通道四个梯度为 0、1、1、2，权重就是 1。某处激活为 3。另一通道权重 −0.5、激活 4，扣去 2。热度为 1。若第二通道激活翻倍，热度就降至零。',
  ),
  experiment: t(
    'Table 1 evaluates weakly supervised localization on ILSVRC 2015 validation. Grad-CAM retains the classifier’s top-one classification error of 30.38%. The CAM architecture in this comparison has 33.40% classification error. In a separate study people identified the depicted category 61.23% of the time with Guided Grad-CAM versus 44.44% with Guided Backpropagation.',
    '表 1 在 ILSVRC 2015 验证集评估弱监督定位。Grad-CAM 保留分类器原有的首选分类错误率 30.38%。对应 CAM 架构的分类错误率为 33.40%。另一个实验中，使用 Guided Grad-CAM 时人们辨认目标类别的正确率为 61.23%，使用引导反传则为 44.44%。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Which map gives the lower top-one localization error?',
      '哪种图的首选定位错误率更低？',
    ),
    metric: t('Top-one localization error', '首选定位错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Backprop', '反向传播'), 61.12],
      [t('CAM', 'CAM'), 57.2],
      [t('Grad-CAM', 'Grad-CAM'), 56.51],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, ILSVRC 2015 validation, top-one localization column',
      '表 1，ILSVRC 2015 验证集，首选定位列',
    ),
  },
  interpretation: t(
    'Grad-CAM improves over CAM by 0.69 points here. In the top-five localization column CAM has 45.14% error against 46.41% for Grad-CAM. Switching the column reverses the order.',
    '在这里 Grad-CAM 比 CAM 好 0.69 个百分点。前五定位错误率则是 CAM 45.14%，Grad-CAM 46.41%。换一列，名次就反过来。',
  ),
  caveat: t(
    'A bright spot shows local positive evidence under this aggregation. It need not cover the whole object or prove a causal dependence. Enlarging a coarse grid cannot restore unmeasured spatial detail.',
    '亮斑表示这种汇总下的局部正证据。它未必覆盖整个物体，也不能证明因果依赖。放大粗网格无法恢复未测到的空间细节。',
  ),
  next: {
    title: '“Why Should I Trust You?”: Explaining the Predictions of Any Classifier',
    url: 'https://arxiv.org/pdf/1602.04938v3',
    guide: 'why-should-i-trust-you',
    where: t(
      'LIME, local surrogate objective and image explanations',
      'LIME，局部代理目标与图像解释',
    ),
    lesson: t(
      'Compare gradients inside a network with fitting a simple model to predictions on altered regions. They probe different notions of local evidence and require different access to the model.',
      '对照网络内部梯度与基于区域变化后的预测拟合简单模型。两者考察的局部证据不同，对模型访问的要求也不同。',
    ),
  },
  checks: [
    [
      t('Why can a dark region still matter?', '暗区为什么也可能重要？'),
      t(
        'Negative weighted evidence is clipped at zero. Gradients can also be locally small even when a large input change would matter.',
        '负的加权证据被截到零。即使输入大幅变化会有影响，局部梯度也可能很小。',
      ),
    ],
    [
      t(
        'Is the guided user-study score a box localization score?',
        '引导版的用户实验得分是框定位分数吗？',
      ),
      t(
        'No. People identified the category being visualized. The localization table evaluates predicted object location under a separate rule.',
        '不是。人们辨认的是被解释的类别。定位表按另一套规则评测预测物体位置。',
      ),
    ],
  ],
  locations: t(
    'Section 3, Table 1 on p. 6 and Section 5.1 on p. 7.',
    '第 3 节、第 6 页表 1 与第 7 页第 5.1 节。',
  ),
  model: trace(
    'experiment',
    t('At what point does a heat-map cell go dark?', '热图中的一格何时变暗？'),
    t('Second activation', '第二通道激活'),
    t(
      'Fix positive evidence at 3 and the second channel weight at −0.5. Change only its activation, then apply the final rectifier.',
      '正向证据固定为 3，第二通道权重为 −0.5。只改其激活，再应用最后的整流。',
    ),
    4,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    {
      label: t('Contribution', '通道贡献'),
      tex: String.raw`-0.5\cdot @x`,
      compute: (x) => -0.5 * x,
    },
    { label: t('Signed sum', '带符号和'), tex: String.raw`3+@a`, compute: (_x, a) => 3 + a },
    {
      label: t('Heat value', '热度'),
      tex: String.raw`\max(0,@b)`,
      compute: (_x, _a, b) => Math.max(0, b),
    },
  ),
} satisfies Review;
