import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'reducing-dimensionality-data-neural-networks',
  edition: 'Science 2006',
  question: t('Can a single number remember a bent curve?', '一个数能记住一条弯曲的线吗？'),
  baseline: t(
    'Imagine data points tracing a parabola. A straight line through the cloud cuts across the bend. A nonlinear decoder can take one coordinate and put the bend back. The paper asks how to learn such a compact code from high-dimensional data when a deep encoder and decoder are difficult to optimize from scratch.',
    '设数据点沿抛物线排列。穿过点云的直线会切过弯道。非线性解码器却能用一个坐标还原弯曲形状。论文问的是，当深层编码器和解码器难以从零优化时，怎样从高维数据学习这种紧凑编码。',
  ),
  mechanism: t(
    'Learn a stack of restricted Boltzmann machines one layer at a time. Each learns connections between visible variables v and hidden variables h. Use the hidden representation to train the next layer. Unroll the stack into an encoder E and a decoder D, initializing the reverse path from transposed connections. Fine-tune the whole reconstruction with backpropagation.',
    '逐层训练一叠受限玻尔兹曼机。每层学习可见变量 v 与隐藏变量 h 之间的连接。用隐藏表示训练下一层。将这叠网络展开成编码器 E 与解码器 D，用转置连接初始化反向路径。最后通过反向传播微调整套重建网络。',
  ),
  formula: String.raw`\begin{aligned}\mathcal E(v,h)&=-b^\top v-c^\top h-v^\top Wh\\p(v,h)&\propto e^{-\mathcal E(v,h)}\\z&=E(x),\qquad \hat x=D(z),\qquad e(x)=\|x-\hat x\|_2^2\end{aligned}`,
  walk: t(
    'For a toy point (0.5,0.25), keep only the first coordinate z. The decoder (z,0) makes squared error 0.0625. The decoder (z,z²) is exact on the entire parabola. This baseline is a fixed line chosen to show curvature, without fitting principal components.',
    '示例点为 (0.5,0.25)，只保留首坐标 z。解码器 (z,0) 的平方误差是 0.0625。解码器 (z,z²) 在整条抛物线上都精确。这里人为选定一条直线作基线以展示弯曲，并未拟合主成分。',
  ),
  experiment: t(
    'Figure 2B compares reconstruction of handwritten digits at 30 code dimensions. Read the caption in the order of the image rows. The authors report average squared errors for the autoencoder, logistic principal component analysis and ordinary principal component analysis (PCA). The curve images in panel A use a different budget.',
    '图 2B 在 30 维编码下比较手写数字重建。要按图片行的顺序读图注。作者依次给出自编码器、逻辑主成分分析和普通主成分分析（PCA）的平均平方误差。A 图的曲线图像使用另一种预算。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much error remains with 30 coordinates?', '留下 30 个坐标，误差还有多少？'),
    metric: t('Mean squared reconstruction error per digit', '每个数字的平均重建平方误差'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('PCA', 'PCA'), 13.87],
      [t('Logistic PCA', '逻辑 PCA'), 8.01],
      [t('Autoencoder', '自编码器'), 3.0],
    ],
    pair: [0, 2],
    at: t(
      'Figure 2B, digit reconstruction, 30-dimensional code, per-image squared errors',
      '图 2B，数字重建，30 维编码，逐图平方误差',
    ),
  },
  interpretation: t(
    'The autoencoder lowers error by 5.01 relative to logistic PCA. Panel A separately reports 1.44 for a six-dimensional autoencoder and 7.64 for six-dimensional logistic PCA. Directly comparing error values across these two image sets would change the target.',
    '相对逻辑 PCA，自编码器误差低 5.01。A 图另报六维自编码器为 1.44，六维逻辑 PCA 为 7.64。直接跨两组图像比较误差数值会改变目标。',
  ),
  caveat: t(
    'Reconstruction can preserve irrelevant detail while losing information needed by a classifier. The theoretical argument for pretraining has restrictions that do not cover every shrinking stack used here. Evaluate downstream usefulness separately.',
    '重建可能保留无关细节，却丢掉分类需要的信息。预训练的理论论证带有条件，未覆盖这里所有逐层变窄的网络。下游用途还需另测。',
  ),
  next: {
    title: 'On Lines and Planes of Closest Fit to Systems of Points in Space',
    url: 'https://pca.narod.ru/pearson1901.pdf',
    guide: 'lines-planes-closest-fit-systems',
    where: t(
      'Pearson’s closest-fitting lines and planes, perpendicular distance criterion',
      '皮尔逊的最佳拟合直线与平面，垂直距离准则',
    ),
    lesson: t(
      'Linear PCA finds an affine subspace after centering. A nonlinear decoder can trace a curved surface with the same number of coordinates. Compare reconstruction at a fixed code dimension.',
      '线性 PCA 在中心化后寻找仿射子空间。非线性解码器可用相同坐标数描出曲面。应固定编码维数比较重建。',
    ),
  },
  checks: [
    [
      t(
        'Is a 30-dimensional real code necessarily a 30-bit file?',
        '30 维实数编码一定是 30 比特文件吗？',
      ),
      t(
        'No. Storage depends on numerical precision, quantization and the decoder that must be available to read it.',
        '不是。存储量取决于数值精度、量化方式和读取所需的解码器。',
      ),
    ],
    [
      t(
        'Can the curved decoder restore two different points with the same z?',
        '曲线解码器能从同一个 z 还原两个不同的点吗？',
      ),
      t(
        'A deterministic decoder gives one reconstruction per code. Folding distinct inputs onto exactly the same code loses the distinction.',
        '确定性解码器对每个编码只给一份重建。若不同输入被压成完全相同的编码，区别就丢了。',
      ),
    ],
  ],
  locations: t(
    'Figure 1 for layerwise initialization, Figure 2A–B on p. 2 and the qualifications on p. 4.',
    '图 1 的逐层初始化、第 2 页图 2A–B 与第 4 页的限定条件。',
  ),
  model: trace(
    'experiment',
    t('What does a straight decoder lose on a bend?', '直线解码器在弯道丢掉什么？'),
    t('Code z', '编码 z'),
    t(
      'Encode points (z,z²) as z. Compare the fixed decoder (z,0) against the exact curved decoder (z,z²). The horizontal error is zero.',
      '将点 (z,z²) 编为 z。将固定解码器 (z,0) 与精确的曲线解码器 (z,z²) 对照。水平误差为零。',
    ),
    8,
    [-2.0, -1.5, -1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0],
    { label: t('True height', '真实高度'), tex: String.raw`@x^2`, compute: (x) => x ** 2 },
    { label: t('Vertical residual', '纵向残差'), tex: String.raw`@a-0`, compute: (_x, a) => a - 0 },
    {
      label: t('Squared error', '平方误差'),
      tex: String.raw`@b^2`,
      compute: (_x, _a, b) => b ** 2,
    },
  ),
} satisfies Review;
