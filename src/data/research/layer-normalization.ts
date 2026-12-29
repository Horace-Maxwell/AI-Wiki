import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'layer-normalization',
  edition: 'arXiv 1607.06450v1',
  question: t(
    'How do you normalize a single sentence when it arrives alone?',
    '只有一个句子进来，怎么归一化？',
  ),
  baseline: t(
    'One row of a data table contains all features of a single example. To normalize one column across examples, we need other rows or stored statistics. Layer normalization turns the calculation sideways. Each example supplies its own reference values, useful when sequences have different lengths.',
    '数据表一行装着单个样本的所有特征。要跨样本归一化一列，需要其他行或存好的统计量。层归一化把计算转了个方向。每个样本提供自己的参照值，适合长度不一的序列。',
  ),
  mechanism: t(
    'For H hidden coordinates of one example at one time, compute their mean and variance. Center and normalize each coordinate using these same statistics. Then give each coordinate its own gain g and bias b. In a recurrent model the statistics are recomputed at each step while the learned parameters can be shared across time.',
    '对一个样本同一时刻的 H 个隐藏坐标求均值和方差。每个坐标用同一份统计量居中并归一化，再配上各自的增益 g 和偏置 b。循环模型每步重算统计量，学到的参数却能跨时间共享。',
  ),
  formula: String.raw`\begin{aligned}\mu&=H^{-1}\sum_i a_i,\quad v=H^{-1}\sum_i(a_i-\mu)^2\\y_i&=g_i\frac{a_i-\mu}{\sqrt{v+\epsilon}}+b_i\end{aligned}`,
  walk: t(
    'For the row (1,3,5), the mean is 3 and variance is 8/3. With unit gain, zero bias and negligible ε the first normalized coordinate is about −1.225. Add 10 to all three values. The mean also increases by 10 and the centered values stay identical.',
    '一行 (1,3,5) 的均值为 3，方差为 8/3。单位增益、零偏置且 ε 可忽略时，首坐标归一化后约为 −1.225。三项都加 10，均值也加 10，居中值完全不变。',
  ),
  experiment: t(
    'Table 2 averages five MS COCO test splits. Order embeddings (OE) retrieve captions from images and images from captions. In the image retrieval direction recall at rank one moves from 37.8% to 38.9%. Section 6.1 reports reaching the best validation model in about 60% of the baseline time.',
    '表 2 对 MS COCO 的五个测试划分取平均。序嵌入（OE）既可由图找句，也可由句找图。找图方向首位召回率由 37.8% 升到 38.9%。第 6.1 节报告达到最佳验证模型约需基线时间的 60%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What happens when an image is used to find a caption?', '用图片找描述时呢？'),
    metric: t('Caption retrieval R@1', '描述检索首位召回率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('OE', 'OE'), 46.6],
      [t('OE + LN', 'OE + LN'), 48.5],
    ],
    pair: [0, 1],
    at: t(
      'Table 2, authors’ OE baseline and layer-normalized model, caption retrieval column',
      '表 2，作者的 OE 基线与层归一化模型，描述检索列',
    ),
  },
  interpretation: t(
    'Caption retrieval improves by 1.9 points and the reverse direction by 1.1. A higher recall at one means more queries place a valid match first. It does not directly give the mean rank of all correct matches.',
    '找描述提升 1.9 个百分点，反向提升 1.1。首位召回率更高，意味着更多查询把有效匹配排在首位。它不能直接给出所有正确匹配的平均名次。',
  ),
  caveat: t(
    'Pooling statistics over unlike coordinates changes the information retained. The convolutional comparisons in Section 6.7 favor batch normalization in that setting. Results for recurrent networks need separate confirmation in other architectures.',
    '汇总性质各异的坐标会改变保留下来的信息。第 6.7 节的卷积实验中批归一化更占优势。循环网络的结果用于其他架构时要另行验证。',
  ),
  next: {
    title:
      'Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift',
    url: 'https://proceedings.mlr.press/v37/ioffe15.pdf',
    guide: 'batch-normalization',
    where: t('Batch Normalization, Algorithms 1–2', '批归一化，算法 1–2'),
    lesson: t(
      'Change a second training example and watch which normalization rule changes the first example. Then compare whether each rule needs stored population estimates during inference.',
      '改变第二个训练样本，看哪种归一化会影响第一个样本。再比较两种方法推理时是否需要存好的总体估计。',
    ),
  },
  checks: [
    [
      t('What if all coordinates are equal?', '所有坐标都相等会怎样？'),
      t(
        'The variance is zero. With a positive numerical stabilizer ε, every normalized coordinate is zero and the output consists of the biases.',
        '方差为零。加入正的数值稳定项 ε 后，各归一化坐标都是零，输出只剩偏置。',
      ),
    ],
    [
      t('Does the final output necessarily have zero mean?', '最终输出一定均值为零吗？'),
      t(
        'The centered standardized values have zero mean. Coordinate-specific gains and biases can change it.',
        '居中标准化后的数值均值为零，各坐标独立的增益和偏置可以改变它。',
      ),
    ],
  ],
  locations: t(
    'Sections 2–3, Table 2 on p. 6 and Sections 6.1 and 6.7.',
    '第 2–3 节、第 6 页表 2 与第 6.1、6.7 节。',
  ),
  model: trace(
    'experiment',
    t('How can a neighbor move your normalized feature?', '邻近特征怎样改变你的归一化结果？'),
    t('Third coordinate', '第三个坐标'),
    t(
      'Use one row (1,3,x), gain 1, bias 0 and ε = 0.01. Keep the first coordinate fixed while varying the third feature of the same example.',
      '仅一行 (1,3,x)，增益 1，偏置 0，ε = 0.01。固定首坐标，改变同一样本的第三个特征。',
    ),
    9,
    [-6.0, -4.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
    { label: t('Row mean', '行均值'), tex: String.raw`(4+@x)/3`, compute: (x) => (4 + x) / 3 },
    {
      label: t('Row variance', '行方差'),
      tex: String.raw`\frac{10+@x^2}{3}-@a^2`,
      compute: (x, a) => (10 + x ** 2) / 3 - a ** 2,
    },
    {
      label: t('First output', '首坐标输出'),
      tex: String.raw`\frac{1-@a}{\sqrt{@b+0.01}}`,
      compute: (_x, a, b) => (1 - a) / Math.sqrt(b + 0.01),
    },
  ),
} satisfies Review;
