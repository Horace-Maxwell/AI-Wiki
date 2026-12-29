import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'very-deep-convolutional-networks-large',
  edition: 'ICLR, 2015',
  question: t(
    'Why put three small windows where one large window would fit?',
    '一扇大窗能看完，为什么叠三扇小窗？',
  ),
  baseline: t(
    'Suppose one output needs information from seven neighboring pixels on each axis. A single 7 by 7 filter covers them all. Three successive 3 by 3 convolutions can reach the same area, with room for a nonlinear decision after each layer.',
    '假设一个输出需要看到横纵各七个像素。一层 7 乘 7 滤波器能覆盖这块区域。连续三层 3 乘 3 卷积也能看到同样大的区域，每层之后还可插入非线性判断。',
  ),
  mechanism: t(
    'For stride one, no dilation and no pooling between layers, a kernel of side k adds k − 1 to receptive-field width. If every layer has C input and output channels, count one kernel for each channel pair. The count below omits biases and compares the theoretical field of an interior unit.',
    '步长为一、不空洞采样且层间不池化时，边长 k 的卷积核让感受野宽度增加 k − 1。若每层输入与输出都为 C 个通道，每对通道用一个卷积核。下式忽略偏置，比较内部单元的理论感受野。',
  ),
  formula: String.raw`\begin{aligned}r_0&=1,\quad r_\ell=r_{\ell-1}+k_\ell-1\\r_3&=1+3(3-1)=7\\P_{\rm stack}&=27C^2,\qquad P_{\rm wide}=49C^2\end{aligned}`,
  walk: t(
    'For 64 channels the stack needs 110,592 kernel weights. The single large convolution needs 200,704. The stack saves 90,112, roughly 45%. With nonlinearities it also computes a different family of functions.',
    '取 64 个通道，叠层需要 110,592 个核权重。单个大卷积需要 200,704 个。叠层省了 90,112 个，约 45%。加入非线性后，它能计算的函数族也不同。',
  ),
  experiment: t(
    'Table 3 compares ImageNet validation errors. Fix both the training and test short side to 256 pixels. Configuration A has 11 weight layers, D has 16 and E has 19. A top-five miss means the correct class is absent from the five highest scores.',
    '表 3 比较 ImageNet 验证误差。固定训练与测试短边为 256 像素。配置 A 有 11 个带权层，D 有 16 个，E 有 19 个。前五错误表示得分最高的五类中没有正确类别。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does every extra layer help at one scale?', '固定尺度时，每次加深都有用吗？'),
    metric: t('Top-five validation error', '验证集前五错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('A', 'A'), 10.4],
      [t('B', 'B'), 9.9],
      [t('C', 'C'), 9.4],
      [t('D', 'D'), 8.8],
      [t('E', 'E'), 9.0],
    ],
    pair: [0, 4],
    at: t('Table 3, S = Q = 256, single-scale evaluation', '表 3，S = Q = 256，单尺度评测'),
  },
  interpretation: t(
    'A to E improves by 1.4 points, yet E trails D by 0.2. The later two-model result of 6.8% uses multiple scales, crops and dense evaluation on the test set. It answers a different question.',
    '从 A 到 E 改善了 1.4 个百分点，E 却比 D 差 0.2 个点。后来的双模型结果 6.8% 使用多尺度、裁剪与稠密评测，取自测试集，回答的是另一个问题。',
  ),
  caveat: t(
    'A smaller kernel count does not guarantee lower latency. Each new layer moves activations and adds sequential work. Configurations also differ in where they use 1 by 1 filters.',
    '卷积核参数较少未必延迟较低。每添一层都要传输激活并增加串行工作。各配置使用 1 乘 1 滤波器的位置也不同。',
  ),
  next: {
    title: 'Going Deeper with Convolutions',
    url: 'https://www.cv-foundation.org/openaccess/content_cvpr_2015/papers/Szegedy_Going_Deeper_With_2015_CVPR_paper.pdf',
    guide: 'going-deeper-convolutions',
    where: t(
      'Going Deeper with Convolutions, Inception module and Table 3',
      '《更深的卷积网络》的 Inception 模块与表 3',
    ),
    lesson: t(
      'VGG stacks spatial filters. Inception also places different receptive fields side by side and uses channel projections to limit cost. Count channel pairs before comparing them.',
      'VGG 纵向叠加空间滤波器。Inception 还会并列不同感受野，用通道投影控制开销。比较前先数通道对。',
    ),
  },
  checks: [
    [
      t(
        'Can one linear convolution reproduce three layers with ReLU for every input?',
        '一个线性卷积能对所有输入复现三层含 ReLU 的网络吗？',
      ),
      t(
        'Generally no. A single linear map cannot reproduce the input-dependent switches created by rectification.',
        '一般不能。单个线性映射无法复现整流带来的、随输入变化的开关。',
      ),
    ],
    [
      t(
        'If the channel width doubles throughout, what happens to the parameter saving?',
        '所有通道宽度都翻倍，省下的参数数目如何变化？',
      ),
      t(
        'Both counts scale with the square of width. The absolute saving quadruples while the fraction stays fixed.',
        '两种计数都随宽度的平方变化。省下的绝对数变为四倍，比例不变。',
      ),
    ],
  ],
  locations: t(
    'Section 2.3, Section 4.1, Table 3 on p. 6 and Table 7 on p. 8.',
    '第 2.3 节、第 4.1 节、第 6 页表 3 与第 8 页表 7。',
  ),
  model: trace(
    'experiment',
    t('What is the price of a seven-pixel field?', '七像素宽的感受野要花多少权重？'),
    t('Channel width', '通道宽度'),
    t(
      'Keep channel counts equal at each layer. Compare one 7 × 7 convolution with three 3 × 3 convolutions. Count kernel weights only.',
      '每层通道数相同。把一个 7 × 7 卷积与三个 3 × 3 卷积对照。只数卷积核权重。',
    ),
    5,
    [1.0, 4.0, 8.0, 16.0, 32.0, 64.0, 96.0, 128.0, 192.0, 256.0],
    { label: t('Channel pairs', '通道对数'), tex: String.raw`@x^2`, compute: (x) => x ** 2 },
    {
      label: t('Stack weights', '叠层权重'),
      tex: String.raw`27\cdot @a`,
      compute: (_x, a) => 27 * a,
    },
    {
      label: t('Weights saved', '省下权重'),
      tex: String.raw`49\cdot @a-@b`,
      compute: (_x, a, b) => 49 * a - b,
    },
  ),
} satisfies Review;
