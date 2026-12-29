import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'gradient-based-learning-applied-document',
  edition: 'Proceedings of the IEEE 1998',
  fullText: 'https://vision.stanford.edu/cs598_spring07/papers/Lecun98.pdf',
  question: t(
    'Why does a stroke detector learned in one corner work in another?',
    '在一个角学到的笔画检测器，怎么也能用在另一个角？',
  ),
  baseline: t(
    'A handwritten 7 may drift a few pixels inside its box. A fully connected layer can learn separate rules at every position. A convolutional layer reuses one rule over the image. When the stroke moves, the strongest response can move along with it.',
    '手写的 7 在框里可能偏几像素。全连接层可以给每个位置各学一套规则。卷积层让同一套规则遍历图像。笔画移动时，最强响应也能跟着移动。',
  ),
  mechanism: t(
    'In LeNet-5 the first convolution C1 sees a single 32 × 32 input. Each of six maps uses a 5 × 5 kernel and a bias shared across positions. A nonlinear function φ follows the local weighted sum. With stride one and no padding, moving the window to the last valid position determines output width. Backpropagation adds contributions from every use of a shared weight.',
    'LeNet-5 的第一卷积层 C1 读取单通道 32 × 32 输入。六张特征图各用一个 5 × 5 核与一个偏置，跨位置共享。局部加权和之后接非线性函数 φ。步长为一且无填充时，窗口可移到的最后位置决定输出宽度。反传会把共享权重在各处使用产生的贡献相加。',
  ),
  formula: String.raw`\begin{aligned}y_{kij}&=\phi\!\left(b_k+\sum_{u,v}W_{kuv}x_{i+u,j+v}\right)\\H_{\rm out}&=32-5+1=28\\P&=6(5^2+1)=156\end{aligned}`,
  walk: t(
    'There are 6 × 28 × 28 = 4,704 output activations. Each uses 26 coefficients including the bias, giving 122,304 connections if counted separately. Only 156 parameters need to be learned. The difference between uses and values is the saving.',
    '输出激活共有 6 × 28 × 28 = 4,704 个。每个含偏置使用 26 个系数，逐处计数有 122,304 条连接。真正要学习的只有 156 个参数。使用次数与独立数值个数的差距就是节省所在。',
  ),
  experiment: t(
    'Figure 9 compares models on the MNIST test digits. Plain LeNet-5 has 0.95% error. Training with distorted examples reduces that to 0.8%. A polynomial support vector method with distortions also reaches 0.8%. These tests classify size-normalized single digits.',
    '图 9 在 MNIST 测试数字上比较模型。普通 LeNet-5 的错误率为 0.95%，加入形变样本训练后降到 0.8%。使用形变的多项式支持向量方法也达到 0.8%。测试对象是尺寸归一化的单个数字。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What did deformed training examples change?', '训练时加形变样本改变了什么？'),
    metric: t('MNIST test error', 'MNIST 测试错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('LeNet-5', 'LeNet-5'), 0.95],
      [t('LeNet-5 · distortions', 'LeNet-5 · 形变'), 0.8],
      [t('Boosted LeNet-4 · distortions', '提升集成 LeNet-4 · 形变'), 0.7],
    ],
    pair: [0, 2],
    at: t(
      'Figure 9, selected rows. The boosted row changes model and combination rule.',
      '图 9 选取的行。提升集成行还改变了模型与组合规则。',
    ),
  },
  interpretation: t(
    'For LeNet-5 the difference is 0.15 percentage points, about 15 digits per 10,000 at the displayed rates. The boosted row cannot establish a further gain from distortion alone.',
    '对 LeNet-5 而言相差 0.15 个百分点，按显示比例每 10,000 个数字约差 15 个。提升集成那行无法证明额外提升单来自形变。',
  ),
  caveat: t(
    'Convolution alone moves the response with the input under suitable boundary conditions. Classification invariance needs further operations. A full document reader must also find, segment and combine characters, introducing other errors.',
    '在合适的边界条件下，卷积本身让响应随输入移动。分类结果要保持不变还需后续处理。完整文档阅读器还要寻找、切分、组合字符，会引入其他错误。',
  ),
  next: {
    title: 'ImageNet Classification with Deep Convolutional Neural Networks',
    url: 'https://proceedings.neurips.cc/paper_files/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf',
    guide: 'imagenet-classification-deep-convolutional-neural',
    where: t(
      'ImageNet classification with deep convolutional networks, Figure 1 and Section 4',
      '深度卷积网络的 ImageNet 分类，图 1 和第 4 节',
    ),
    lesson: t(
      'Keep weight sharing and examine what changes when moving to color photos. Different activations, augmentation and regularization address scale and overfitting in the later network.',
      '保留权重共享，再看转向彩色照片时改了什么。后来的网络通过不同激活、增强和正则化处理规模与过拟合问题。',
    ),
  },
  checks: [
    [
      t(
        'If the input grows to 40 × 40, how many weights and biases does C1 learn?',
        '输入变为 40 × 40，C1 要学多少权重和偏置？',
      ),
      t(
        'Still 156. The number of window positions increases, but each map reuses its own kernel.',
        '仍是 156。窗口位置变多，每张图仍复用自己的核。',
      ),
    ],
    [
      t('What changes if the input has three channels?', '输入改成三通道呢？'),
      t(
        'Each filter now needs 3 × 25 weights and one bias. Six filters require 456 trainable values.',
        '每个滤波器需要 3 × 25 个权重和一个偏置。六个滤波器共需 456 个可训练值。',
      ),
    ],
  ],
  locations: t(
    'LeNet-5 C1 description on PDF p. 7, Figures 8–9 and the distortion comparison on pp. 11–12.',
    'PDF 第 7 页 LeNet-5 的 C1 说明、图 8–9 与第 11–12 页的形变比较。',
  ),
  model: trace(
    'experiment',
    t('How often do 156 parameters get reused?', '156 个参数要用多少次？'),
    t('Input side', '输入边长'),
    t(
      'One grayscale input, six 5 × 5 filters with bias, stride one, no padding. Vary input side length and count coefficient uses including biases.',
      '单通道灰度输入，六个带偏置的 5 × 5 滤波器，步长为一，无填充。改变输入边长，计算含偏置的系数使用次数。',
    ),
    8,
    [5.0, 6.0, 8.0, 12.0, 16.0, 20.0, 24.0, 28.0, 32.0, 36.0, 40.0],
    { label: t('Output side', '输出边长'), tex: String.raw`@x-5+1`, compute: (x) => x - 5 + 1 },
    {
      label: t('Activations', '激活数'),
      tex: String.raw`6\cdot @a^2`,
      compute: (_x, a) => 6 * a ** 2,
    },
    {
      label: t('Coefficient uses', '系数使用次数'),
      tex: String.raw`26\cdot @b`,
      compute: (_x, _a, b) => 26 * b,
    },
  ),
} satisfies Review;
