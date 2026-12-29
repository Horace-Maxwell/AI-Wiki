import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'visualizing-data-using-t-sne',
  edition: 'JMLR 2008',
  question: t(
    'If two islands on a map are far apart, are their data equally far apart?',
    '图上两座小岛隔得远，原数据也相隔那么远吗？',
  ),
  baseline: t(
    'A large spreadsheet can hide small neighborhoods of similar rows. A two-dimensional plot has much less room. t-SNE asks which points would choose one another as neighbors and tries to preserve those choices. The distances between isolated groups are not the main currency of the objective.',
    '大表格里可能藏着一小群群相似的行。二维图容纳关系的空间有限。t-SNE 问哪些点会互选为近邻，再尝试保留这些选择。目标函数主要关注的并非孤立群体之间的距离。',
  ),
  mechanism: t(
    'Around each input point use a Gaussian with a bandwidth chosen to match a target perplexity. Normalize over other points and symmetrize to get p. For plotted coordinates y use a Student kernel with one degree of freedom and normalize over all ordered off-diagonal pairs to get q. Minimize KL divergence from p to q. The heavy tail gives moderately separated points more room.',
    '以每个输入点为中心，用高斯分布并调带宽匹配目标困惑度。对其他点归一化再对称化得到 p。图上坐标 y 使用自由度为一的学生核，对所有有序非对角点对归一化得到 q。最小化从 p 到 q 的 KL 散度。重尾给中等距离的点留出更多空间。',
  ),
  formula: String.raw`\begin{aligned}p_{ij}&=(p_{j\mid i}+p_{i\mid j})/(2N)\\w_{ij}&=(1+\|y_i-y_j\|^2)^{-1},\quad q_{ij}=w_{ij}/\sum_{k\ne l}w_{kl}\\C&=\sum_{i\ne j}p_{ij}\log(p_{ij}/q_{ij})\end{aligned}`,
  walk: t(
    'A pair at distance 1 has weight 0.5. At distance 3 its weight is 0.1. For three points at positions 0, 1 and 3, the third pair has distance 2 and weight 0.2. Counting both directions gives total 1.6, so q for the ordered pair from 0 to 3 is 0.0625.',
    '距离 1 的点对权重为 0.5，距离 3 的为 0.1。三个点放在 0、1、3，另一对距离为 2，权重为 0.2。双向计算总和为 1.6，因此从 0 到 3 的有序点对 q 为 0.0625。',
  ),
  experiment: t(
    'Section 5 embeds 6,000 randomly selected MNIST digits using random walks informed by all 60,000. A one-nearest-neighbor classifier is evaluated by ten-fold cross-validation. The two representations have 784 and two dimensions. The neighborhood graph uses information beyond each held-out classifier fold.',
    '第 5 节随机选取 6,000 个 MNIST 数字，借助全部 60,000 个数字提供信息的随机游走嵌入。用十折交叉验证评测一近邻分类器。两种表示分别有 784 维和二维。邻域图用到的信息超出了分类器每折的训练部分。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'Did this digit map preserve useful local neighbors?',
      '这张数字图保留了有用的近邻吗？',
    ),
    metric: t('One-neighbor error', '一近邻错误率'),
    unit: '%',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Original pixels', '原始像素'), 5.75],
      [t('Random-walk t-SNE', '随机游走 t-SNE'), 5.13],
    ],
    pair: [0, 1],
    at: t(
      'Section 5, p. 17, ten-fold nearest-neighbor evaluation of the mapped digits',
      '第 5 节第 17 页，映射数字的十折近邻评测',
    ),
  },
  interpretation: t(
    'The difference is 0.62 percentage points. This tests local label agreement on a particular map. It does not evaluate a mapping function trained without access to future points or establish that large distances are faithful.',
    '差值为 0.62 个百分点。它检验特定图上的局部标签一致性。并未评测一个完全没见过未来点的映射函数，也不能证明远距离忠实。',
  ),
  caveat: t(
    'Initialization and perplexity can change the layout. Dense pair calculations scale quadratically. Compare several runs and inspect original-space neighbors before treating an apparent island as a class.',
    '初值和困惑度都会改变布局。稠密点对计算量按平方增长。把某座小岛当成一个类别之前，应比较多次运行并检查原空间近邻。',
  ),
  next: {
    title: 'On Lines and Planes of Closest Fit to Systems of Points in Space',
    url: 'https://pca.narod.ru/pearson1901.pdf',
    guide: 'lines-planes-closest-fit-systems',
    where: t('Pearson, the perpendicular projection criterion', '皮尔逊的垂距投影准则'),
    lesson: t(
      'A linear principal plane minimizes squared reconstruction error. t-SNE minimizes a discrepancy between pair probabilities. A better reconstruction need not make a clearer neighborhood plot.',
      '线性主平面最小化重建平方误差。t-SNE 最小化点对概率之差。重建更好不一定让邻域图更清楚。',
    ),
  },
  checks: [
    [
      t('If the whole plot is rotated, does the loss change?', '将整张图旋转，损失会变吗？'),
      t(
        'Rotation preserves pairwise distances and therefore every q. The orientation of the axes has no intrinsic meaning here.',
        '旋转保持点对距离，所有 q 因此不变。这里坐标轴朝向没有内在含义。',
      ),
    ],
    [
      t('Why does a lost close neighbor cost so much?', '丢掉一个近邻为什么代价很高？'),
      t(
        'A pair with substantial p but tiny q contributes a large positive p log(p/q). A pair with tiny p has less direct weight in that sum.',
        'p 较大而 q 极小的点对会贡献很大的正值 p log(p/q)。p 极小的点对在和式中的直接权重较小。',
      ),
    ],
  ],
  locations: t(
    'Sections 3–4 on the objective and examples, Section 5 on p. 17, Section 6.2 on limitations.',
    '第 3–4 节目标与示例、第 17 页第 5 节和第 6.2 节的局限。',
  ),
  model: trace(
    'experiment',
    t('How does moving one point change two pair weights?', '移动一个点怎样改变两对权重？'),
    t('Third position x', '第三点位置 x'),
    t(
      'Put three labeled points on a line at 0, 1 and x, with x above 1. The fixed pair has weight 0.5. Normalize both directions for all three pairs.',
      '把三个有编号的点放在直线的 0、1 与 x，x 大于 1。固定点对权重为 0.5。三对都要双向计入归一化。',
    ),
    5,
    [1.1, 1.25, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0],
    {
      label: t('Weight from 0', '与 0 的权重'),
      tex: String.raw`\frac1{1+@x^2}`,
      compute: (x) => 1 / (1 + x ** 2),
    },
    {
      label: t('Weight from 1', '与 1 的权重'),
      tex: String.raw`\frac1{1+(@x-1)^2}`,
      compute: (x, _a) => 1 / (1 + (x - 1) ** 2),
    },
    {
      label: t('Ordered q from 0', '从 0 出发的 q'),
      tex: String.raw`\frac{@a}{2(0.5+@a+@b)}`,
      compute: (_x, a, b) => a / (2 * (0.5 + a + b)),
    },
  ),
} satisfies Review;
