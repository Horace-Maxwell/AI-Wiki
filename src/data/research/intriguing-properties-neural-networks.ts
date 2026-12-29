import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'intriguing-properties-neural-networks',
  edition: 'ICLR 2014 · arXiv 1312.6199v4',
  question: t(
    'Why can two changes of the same size have different effects on a prediction?',
    '同样大的两次变化，为什么对预测影响不同？',
  ),
  baseline: t(
    'Picture a point beside a straight classification boundary. Walking along the boundary leaves the distance to it unchanged. Walking across it can flip the label in one step. Random noise tests average over directions and can miss a sensitive direction. This paper examined how sensitivity can persist across independently trained classifiers.',
    '想象分类边界旁边有一个点。平行于边界移动，距离不变。横穿边界，走一步就可能改掉标签。随机噪声测试平均了许多方向，可能漏掉敏感方向。论文考察这种敏感性在分别训练的分类器之间能否延续。',
  ),
  mechanism: t(
    'For a score margin m between two labels, assume a Lipschitz bound L on its change per unit of input distance. A perturbation of norm at most r can reduce a positive margin by at most Lr. If every layer obeys a bound, applying them in turn multiplies the factors. Include the margin readout when bounding the whole function.',
    '对两个标签的分差 m，假设输入每变化一个距离单位，分差变化受利普希茨常数 L 限制。范数不超过 r 的扰动最多让正分差减少 Lr。若每层都有上界，逐层应用会把各因子相乘。约束整个函数时，还要把分差读出层算进去。',
  ),
  formula: String.raw`\begin{aligned}|m(x')-m(x)|&\le L\|x'-x\|_2\\L&\le\prod_{\ell=1}^K L_\ell\\m(x')&\ge m(x)-Lr\quad(\|x'-x\|_2\le r)\end{aligned}`,
  walk: t(
    'With initial margin 0.6 and layer bounds 2 and 3, a radius of 0.05 leaves a guaranteed margin of at least 0.3. At radius 0.1 the lower bound reaches zero. The proof becomes inconclusive there, even if the label stays unchanged.',
    '初始分差 0.6，两层上界为 2 和 3。半径 0.05 时保证至少还剩 0.3 的分差。半径 0.1 时下界降为零。此时证明已无法给出确定结论，即便标签实际没有变化。',
  ),
  experiment: t(
    'Table 4 splits 60,000 MNIST training images into disjoint halves of 30,000. The comparison below fixes the receiving network trained on the second half. It contrasts random controls with deliberately selected evaluation examples for a network of the same architecture trained on the first half.',
    '表 4 把 60,000 张 MNIST 训练图分成两个互不重叠的 30,000 张子集。下图固定在后半训练的受测网络。随机对照与专门为前半训练的同架构网络选出的评测样例进行比较。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much did the receiving network’s error vary?', '受测网络的错误率变化多大？'),
    metric: t('Error on the second training split’s model', '后半数据训练的模型错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Gaussian 0.06', '高斯噪声 0.06'), 2.4],
      [t('Selected 0.062', '特选样例 0.062'), 5.9],
      [t('Gaussian 0.1', '高斯噪声 0.1'), 2.7],
      [t('Selected 0.1', '特选样例 0.1'), 43.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 4, primed FC100-100-10 column, reported distortion scales',
      '表 4，带撇号的 FC100-100-10 列，标出原文扰动尺度',
    ),
  },
  interpretation: t(
    'At the reported scale of 0.1 the gap is 40.3 percentage points. At the lower scales the reported magnitudes differ slightly. These conditional error rates do not measure how often a user encounters such examples in ordinary data.',
    '在报告的 0.1 尺度下，差距为 40.3 个百分点。在较小尺度下，两种变化的幅度略有差别。这些有条件的错误率没有衡量普通数据中用户多常遇到这类样例。',
  ),
  caveat: t(
    'A product of worst-case bounds can be loose because the largest changes for different layers may point in incompatible directions. Input norm also need not match perceptual similarity. Ordinary accuracy and robustness require distinct tests.',
    '各层最大变化的方向可能彼此不兼容，逐层最坏上界相乘会很宽松。输入范数也未必符合人的感知相似度。日常精度和稳健性需要分别测试。',
  ),
  next: {
    title: 'Fairness Through Awareness',
    url: 'https://arxiv.org/pdf/1104.3913v2',
    guide: 'fairness-through-awareness',
    where: t('Fairness Through Awareness, Definition 2.1', '《通过感知实现公平》定义 2.1'),
    lesson: t(
      'Both papers compare output changes with input distances. The fairness work chooses a task metric and compares outcome distributions. This robustness argument uses distances between images and a real-valued margin.',
      '两篇都把输出变化与输入距离联系起来。公平性论文选择任务度量，比较结果分布。这里的稳健性论证使用图像距离和实数分差。',
    ),
  },
  checks: [
    [
      t('If the lower bound is negative, must the label flip?', '下界为负就一定会换标签吗？'),
      t(
        'No. A negative lower bound still allows a positive actual margin. It means the bound alone cannot certify the sign.',
        '不会。负下界仍允许实际分差为正，只能说明单靠这个界无法保证符号。',
      ),
    ],
    [
      t('Why use disjoint training halves?', '为什么要把训练集分成不相交的两半？'),
      t(
        'It removes shared training images as a direct explanation for transfer. The models still share architecture and a task distribution.',
        '这能排除共享训练图像这一直接解释。模型仍然共用架构，也面对相同的任务分布。',
      ),
    ],
  ],
  locations: t(
    'Sections 4.2 and 4.3, Table 4 on p. 8 and the upper-bound discussion on p. 9.',
    '第 4.2、4.3 节、第 8 页表 4 和第 9 页上界讨论。',
  ),
  model: trace(
    'experiment',
    t('How long does the guarantee last?', '保证能维持到多远？'),
    t('Input radius', '输入半径'),
    t(
      'Use a two-stage scalar margin with layer bounds 2 and 3. Start at 0.6. Move the radius until the lower bound can no longer rule out a tie.',
      '两阶段标量分差的层上界为 2 和 3。初始值 0.6。移动半径，直到下界无法再排除平局。',
    ),
    5,
    [0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2],
    {
      label: t('First change bound', '第一层变化上界'),
      tex: String.raw`2\cdot @x`,
      compute: (x) => 2 * x,
    },
    {
      label: t('Margin change bound', '分差变化上界'),
      tex: String.raw`\frac{3(100\cdot @a)}{100}`,
      compute: (_x, a) => (3 * (100 * a)) / 100,
    },
    {
      label: t('Guaranteed lower bound', '保证下界'),
      tex: String.raw`\frac{6-10\cdot @b}{10}`,
      compute: (_x, _a, b) => (6 - 10 * b) / 10,
    },
  ),
} satisfies Review;
