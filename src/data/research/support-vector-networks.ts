import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'support-vector-networks',
  edition: 'Machine Learning 1995',
  question: t(
    'Why can a few difficult digits determine the boundary for thousands of others?',
    '为什么少数难认的数字能决定许多样本的分类边界？',
  ),
  baseline: t(
    'Two lines can separate the same training examples perfectly. A support vector network prefers a wide gap between classes in a feature space. If some labels conflict, a soft margin lets the model trade width against violations instead of chasing every outlier.',
    '两条直线都可能完美分开训练样本。支持向量网络倾向于在特征空间里给两类留出宽间隔。若部分标签冲突，软间隔允许在宽度与违例之间取舍，避免追逐每个离群点。',
  ),
  mechanism: t(
    'For labels y equal to +1 or −1, multiply the classifier score by y to get signed margin m. In the linear-slack form, pay C per unit short of one. A kernel K computes an inner product of transformed features φ. The solution uses only training points with nonzero dual coefficients α in its decision sum.',
    '标签 y 取 +1 或 −1。分类分数乘 y 得到带符号的间隔 m。采用线性松弛惩罚时，距离目标一每差一个单位就付 C。核 K 计算变换后特征 φ 的内积。决策和式只用对偶系数 α 非零的训练点。',
  ),
  formula: String.raw`\begin{aligned}m_i&=y_i(w^\top\phi(x_i)+b)\\\min_{w,b}\quad&\tfrac12\|w\|^2+C\sum_i\max(0,1-m_i)\\f(x)&=\sum_i\alpha_i y_i K(x_i,x)+b\end{aligned}`,
  walk: t(
    'For a negative digit class with score −0.4 the signed margin is 0.4. The sign is correct but the hinge loss is 0.6. At score −2 the margin is 2 and the loss is zero. At score +0.5 the prediction is wrong and the loss becomes 1.5.',
    '对负类数字，分数为 −0.4 时带符号间隔是 0.4。虽然符号正确，铰链损失仍有 0.6。分数为 −2 时间隔为 2，损失为零。分数为 +0.5 时预测错误，损失变成 1.5。',
  ),
  experiment: t(
    'The US Postal Service experiment uses 16 × 16 digit images. Table 2 varies polynomial degree. At degree two the reported average is 127 support vectors per classifier. At degree six it is 185. Section 6.2.2 switches to a larger data set with 60,000 training and 10,000 test examples, where ten classifiers together reach 1.1% error.',
    '美国邮政实验使用 16 × 16 数字图像。表 2 改变多项式次数。二次核每个分类器平均有 127 个支持向量，六次核为 185。第 6.2.2 节换到更大的数据集，训练 60,000 个、测试 10,000 个，十个分类器合用达到 1.1% 错误率。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much does a higher-degree kernel help on postal digits?',
      '提高核次数对邮政数字有多大帮助？',
    ),
    metric: t('USPS raw test error', 'USPS 原始测试错误率'),
    unit: '%',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('Degree 1', '一次'), 12.0],
      [t('Degree 2', '二次'), 4.7],
      [t('Degree 3', '三次'), 4.4],
      [t('Degree 4', '四次'), 4.3],
      [t('Degree 6', '六次'), 4.2],
      [t('Degree 7', '七次'), 4.3],
    ],
    pair: [0, 5],
    at: t(
      'Table 2, selected polynomial degrees, raw error column',
      '表 2，部分多项式次数，原始错误率列',
    ),
  },
  interpretation: t(
    'Going from degree one to two gains 7.3 percentage points. From two to six the gain is 0.5. The final step to seven is slightly worse. Table 1 lists human error of 2.5% on these digits.',
    '从一次到二次改善 7.3 个百分点，从二次到六次再改善 0.5 个点。最后升到七次却略差。表 1 所列人类在这组数字上的错误率为 2.5%。',
  ),
  caveat: t(
    'A large implicit feature space can be practical because kernels avoid enumerating its coordinates. Training can still require many pairwise comparisons, and prediction cost depends on how many support vectors remain.',
    '核避免显式列出坐标，因此可以使用很大的隐式特征空间。训练仍可能需要许多两两比较，预测成本也依赖剩余支持向量的数量。',
  ),
  next: {
    title: 'Regression Shrinkage and Selection via the Lasso',
    url: 'https://faculty.cc.gatech.edu/~isbell/reading/papers/lasso.pdf',
    guide: 'regression-shrinkage-selection-lasso',
    where: t('The lasso, constrained regression and shrinkage', '套索回归的约束与收缩'),
    lesson: t(
      'Support vectors yield sparsity over training examples in the dual sum. An L1 penalty on regression coefficients can yield sparsity over input features. Ask which objects are being selected.',
      '支持向量使对偶和式在训练样本上稀疏。回归系数的 L1 惩罚使输入特征稀疏。要先问被选的是哪种对象。',
    ),
  },
  checks: [
    [
      t('Does zero classification error imply zero hinge loss?', '分类全对时铰链损失必为零吗？'),
      t(
        'No. Points correctly classified inside the margin still pay a penalty.',
        '不一定。分类正确但在间隔内部的点仍要付代价。',
      ),
    ],
    [
      t(
        'What is the geometric distance to the plane for a score of 2?',
        '分数为 2 时到超平面的几何距离是多少？',
      ),
      t(
        'For a nonzero normal vector w it is 2 divided by the norm of w in feature space. The score alone omits that scale.',
        '若法向量 w 非零，距离是 2 除以 w 在特征空间的范数。分数本身缺少这一尺度。',
      ),
    ],
  ],
  locations: t(
    'Soft-margin and kernel derivations, Table 2 on PDF p. 16 and Section 6.2.2.',
    '软间隔与核推导、PDF 第 16 页表 2 与第 6.2.2 节。',
  ),
  model: trace(
    'experiment',
    t('When does a correctly classified point stop paying?', '分对了的点何时才不再受罚？'),
    t('Raw score', '原始分数'),
    t(
      'Use label −1 and cost C = 2. Vary the raw score and keep the regularization term fixed. The final value is this example’s contribution only.',
      '标签为 −1，代价 C = 2。改变原始分数，保持正则项不变。最终数值只含此样本的贡献。',
    ),
    4,
    [-2.0, -1.5, -1.0, -0.75, -0.4, -0.25, 0.0, 0.25, 0.5, 1.0, 1.5, 2.0],
    { label: t('Signed margin', '带符号间隔'), tex: String.raw`-@x`, compute: (x) => -x },
    {
      label: t('Hinge loss', '铰链损失'),
      tex: String.raw`\max(0,1-@a)`,
      compute: (_x, a) => Math.max(0, 1 - a),
    },
    {
      label: t('Weighted cost', '加权代价'),
      tex: String.raw`2\cdot @b`,
      compute: (_x, _a, b) => 2 * b,
    },
  ),
} satisfies Review;
