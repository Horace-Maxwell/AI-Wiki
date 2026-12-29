import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'pixel-recurrent-neural-networks',
  edition: 'ICML 2016',
  question: t(
    'Why hide a pixel from a model that already has the training image?',
    '训练图已经摆在眼前，为什么还要挡住某些像素？',
  ),
  baseline: t(
    'A model asked to predict a blue intensity could simply copy it if the receptive field included the answer. PixelRNN arranges the image as a sequence. It can inspect the earlier colors and pixels but must predict the next value from that prefix.',
    '若感受野包含待预测的蓝色强度，模型照抄就行。PixelRNN 给图片排出顺序，只能看先前的颜色与像素，再据此前缀预测下一项。',
  ),
  mechanism: t(
    'Use raster order and within each pixel predict red, then green conditional on red, then blue conditional on both. Each color has 256 possible intensities. Mask A excludes the target at the input. Later mask B can reuse same-position hidden features that are already causal. A diagonal bidirectional LSTM shifts its outputs to respect the order.',
    '按逐行顺序处理像素。每个像素先预测红，再根据红预测绿，最后根据红绿预测蓝。每种颜色有 256 档。首层掩码 A 挡住目标。后续掩码 B 可以利用同位置已经满足因果约束的隐藏特征。对角双向 LSTM 通过平移输出遵守顺序。',
  ),
  formula: String.raw`\begin{aligned}p(x)&=\prod_{i=1}^{d}p(x_i\mid x_{<i})\\{\rm bpd}&=-\frac1d\sum_i\log_2 p(x_i\mid x_{<i})\end{aligned}`,
  walk: t(
    'For one observed RGB triple suppose the three successive probabilities are 1/2, 1/4 and 1/8. The triple has probability 1/64 and costs 6 bits. Dividing by three color dimensions gives 2 bits per dimension. Averaging the probabilities before taking logs would give another answer.',
    '对一个实际 RGB 三元组，若依次得到 1/2、1/4、1/8，联合概率就是 1/64，编码需 6 比特。再除以三个颜色维度，得到每维 2 比特。先平均概率再取对数会算出别的结果。',
  ),
  experiment: t(
    'For 32 × 32 CIFAR-10 color images, Table 5 evaluates test negative log likelihood divided by 3,072 dimensions in bits. Parentheses give training performance. Table 4 uses a different unit for binary MNIST, reporting 79.20 for the seven-layer diagonal model versus 81.30 for PixelCNN in nats per image.',
    '表 5 对 32 × 32 的 CIFAR-10 彩图，用比特表示测试负对数似然，再除以 3,072 个维度。括号里是训练结果。表 4 的二值 MNIST 按每张图的纳特计，七层对角模型为 79.20，PixelCNN 为 81.30。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much does a color value cost on average?', '一个颜色值平均花多少比特？'),
    metric: t('Test bits per dimension', '测试每维比特'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('RIDE', 'RIDE'), 3.47],
      [t('PixelCNN', 'PixelCNN'), 3.14],
      [t('Row LSTM', '逐行 LSTM'), 3.07],
      [t('Diagonal BiLSTM', '对角双向 LSTM'), 3.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 5, CIFAR-10 test, figures outside parentheses',
      '表 5，CIFAR-10 测试，取括号外数字',
    ),
  },
  interpretation: t(
    'The diagonal model saves 0.14 bits per dimension over PixelCNN. Multiplying by 3,072 gives about 430 bits of mean code-length difference per image. Actual compressed files also need a coding scheme.',
    '对角模型比 PixelCNN 每维省 0.14 比特。乘以 3,072，平均每张图的理想码长约差 430 比特。真正的压缩文件还需要编码方案。',
  ),
  caveat: t(
    'Scoring a known image gives access to every correct prefix. Generating a new image must wait for sampled predecessors. Shorter codes also need not correspond to better global object structure.',
    '给已知图片评分时，每个正确前缀都已知。生成新图却得等前面的值采出来。码长缩短也未必让物体整体结构更好。',
  ),
  next: {
    title: 'WaveNet: A Generative Model for Raw Audio',
    url: 'https://arxiv.org/pdf/1609.03499v2',
    guide: 'wavenet',
    where: t('WaveNet, Section 2 and Equation 1', 'WaveNet 第 2 节、公式 1'),
    lesson: t(
      'WaveNet factorizes a waveform in time order and expands its causal receptive field with dilation. Compare the role of a future audio sample with a future pixel.',
      'WaveNet 沿时间分解波形，用空洞卷积扩大因果感受野。可以把未来音频采样点与后面的像素对照起来。',
    ),
  },
  checks: [
    [
      t('May the green prediction see the current red value?', '预测绿时能看本像素的红吗？'),
      t(
        'Yes. Red comes first in the chosen order. Green must still be hidden from its own predictor.',
        '可以。约定的顺序里红在前，绿色目标本身仍须遮住。',
      ),
    ],
    [
      t('What if all 256 levels are equally likely?', '若 256 档等可能呢？'),
      t(
        'Each observation costs log₂ 256 = 8 bits. An RGB triple then costs 24 bits.',
        '每次观测花 log₂ 256 = 8 比特，RGB 三元组就花 24 比特。',
      ),
    ],
  ],
  locations: t(
    'Sections 3.2–3.5, Figure 2, Section 5.3 and Tables 4–5.',
    '第 3.2–3.5 节，图 2、第 5.3 节与表 4–5。',
  ),
  model: trace(
    'experiment',
    t('Can one uncertain color dominate the bill?', '一个难猜的颜色能占去多少码长？'),
    t('Blue cost in bits', '蓝色代价（比特）'),
    t(
      'Red has probability 1/2 and green given red has 1/4. Change the bit cost of the observed blue value. Conditional probabilities are illustrative.',
      '红色概率为 1/2，给定红色后绿色概率为 1/4。改变实际蓝色值的比特代价。条件概率为教学设定。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    {
      label: t('Blue probability', '蓝色条件概率'),
      tex: String.raw`2^{-@x}`,
      compute: (x) => 2 ** -x,
    },
    {
      label: t('Joint RGB probability', 'RGB 联合概率'),
      tex: String.raw`@a/8`,
      compute: (_x, a) => a / 8,
    },
    {
      label: t('Bits per dimension', '每维比特'),
      tex: String.raw`-\log_2(@b)/3`,
      compute: (_x, _a, b) => -Math.log2(b) / 3,
    },
  ),
} satisfies Review;
