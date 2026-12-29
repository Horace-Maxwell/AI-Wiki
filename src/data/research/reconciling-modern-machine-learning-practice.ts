import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'reconciling-modern-machine-learning-practice',
  edition: 'PNAS 2019 · arXiv 1812.11118v2',
  fullText: 'https://arxiv.org/pdf/1812.11118v2',
  question: t(
    'How can two perfect fits disagree everywhere between the data points?',
    '同样穿过所有训练点，两条曲线为什么还会大不一样？',
  ),
  baseline: t(
    'A model with just enough freedom to hit every noisy observation can bend sharply. Add more freedom and there may be many exact fits. The learning rule now decides which one is chosen. The double descent paper asks how test risk behaves on both sides of this transition.',
    '模型刚好能穿过所有含噪观测时，曲线可能弯得很急。自由度再多一些，就可能有许多精确拟合。此时由学习规则决定选哪个。双下降论文研究这道分界线两边测试风险怎样变化。',
  ),
  mechanism: t(
    'For n examples and N features form matrix Φ. Interpolation means Φa = y exactly. Beyond the threshold, if Φ has full row rank and N exceeds n, the minimum Euclidean norm solution is a particular interpolant. A small singular value can amplify the component of the labels in the corresponding direction. More columns can change this conditioning.',
    '用 n 个样本和 N 个特征构成矩阵 Φ。插值意味着 Φa = y 严格成立。超过门槛后，若 Φ 行满秩且 N 大于 n，欧氏范数最小的解就是一种特定插值。小奇异值会放大标签在对应方向上的分量。增加列可能改变这种条件性。',
  ),
  formula: String.raw`\begin{aligned}a_*&=\arg\min_{\Phi a=y}\|a\|_2=\Phi^\top(\Phi\Phi^\top)^{-1}y\\\Phi&=U\Sigma V^\top,\qquad \|a_*\|_2^2=\sum_{i=1}^{n}\frac{(u_i^\top y)^2}{\sigma_i^2}\end{aligned}`,
  walk: t(
    'In two orthogonal directions let the label components both be 1. With singular values 1 and 0.1 the minimum norm is √101, about 10.05. With values 1 and 1 it is √2. Training error remains zero in both cases. This calculation isolates conditioning, leaving test performance open.',
    '在两个正交方向上，标签分量都取 1。奇异值为 1 和 0.1 时，最小范数是 √101，约 10.05。若都是 1，便是 √2。两者训练误差均为零。计算只考察条件性，测试表现仍需另测。',
  ),
  experiment: t(
    'The paper studies random Fourier features on classification and reports a test-risk peak near interpolation. Figure 3 provides a separate one-dimensional illustration. Both random ReLU fits pass through ten data points. The caption scales the coefficient norm by the square root of feature count.',
    '论文用随机傅里叶特征研究分类，报告插值附近有测试风险峰值。图 3 另给一维示例。两条随机 ReLU 拟合曲线都穿过十个数据点。图注用特征数的平方根缩放系数范数。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How different are the two interpolating fits?', '两条插值曲线的系数差多少？'),
    metric: t('Approximate scaled coefficient norm', '缩放后的系数范数约值'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('40 features', '40 个特征'), 695.0],
      [t('4,000 features', '4,000 个特征'), 159.0],
    ],
    pair: [0, 1],
    at: t(
      'Figure 3 caption, random ReLU example, scaled norms reported approximately',
      '图 3 图注，随机 ReLU 示例，所报缩放范数为约数',
    ),
  },
  interpretation: t(
    'The larger fit uses 4,000/40 = 100 times as many features. Its scaled norm falls to 159/695 ≈ 23% of the original. The curve also looks smoother in the figure. To compare test errors we still need predictions on unseen points.',
    '较大模型用的特征数是原来的 4,000/40 = 100 倍。缩放范数降至原来的 159/695 ≈ 23%。图上曲线也更平滑。要比较测试误差，还得看模型对新数据点的预测。',
  ),
  caveat: t(
    'Regularization, the data distribution and the optimizer’s preference among solutions can move or erase the peak. N equal to n is a useful landmark in simple random feature examples. Other models can reach interpolation elsewhere.',
    '正则化、数据分布与优化器对解的偏好都可能移动甚至抹去峰值。简单随机特征例子里，N 等于 n 是有用的路标。其他模型可能在别处达到插值。',
  ),
  next: {
    title: 'Approximation by Superpositions of a Sigmoidal Function',
    url: 'https://web.njit.edu/~usman/courses/cs675_fall20/10.1.1.441.7873.pdf',
    guide: 'approximation-superpositions-sigmoidal-function',
    where: t('Cybenko, Theorem 2 on uniform approximation', 'Cybenko 关于一致逼近的定理 2'),
    lesson: t(
      'The theorem gives the existence of a good approximator when width can grow. This paper asks what a specified fitting rule actually selects and how well that choice predicts new data.',
      '定理说明允许增大宽度时存在好的逼近函数。这篇论文追问指定拟合规则实际选了什么，以及这个选择对新数据的预测表现。',
    ),
  },
  checks: [
    [
      t(
        'Can zero training error rank the two curves in Figure 3?',
        '训练误差为零能给图 3 的两条曲线排名吗？',
      ),
      t(
        'They tie on the observed points. Ranking generalization requires new observations or assumptions connecting the fit to the data distribution.',
        '两者在观测点上打平。要给泛化能力排序，得有新观测或将拟合与分布连接起来的假设。',
      ),
    ],
    [
      t('Why exclude a zero singular value from the formula?', '公式为什么排除零奇异值？'),
      t(
        'The displayed inverse requires full row rank. A zero value invalidates it and some target vectors may become impossible to fit exactly.',
        '所示逆矩阵要求行满秩。零奇异值会让这个逆失效，一些目标向量也可能无法精确拟合。',
      ),
    ],
  ],
  locations: t(
    'Section 2 on random features, Figure 3 on p. 6 and the discussion of inductive bias.',
    '第 2 节随机特征、第 6 页图 3 与归纳偏好的讨论。',
  ),
  model: trace(
    'experiment',
    t('How expensive is a nearly missing direction?', '一个几乎消失的方向要付多少代价？'),
    t('Second singular value', '第二奇异值'),
    t(
      'The two label projections equal 1. Keep one singular value at 1, vary the other above zero and compute the norm of the exact fit.',
      '两个标签投影都是 1。固定一个奇异值为 1，另一个在正数范围内变化，计算精确拟合的范数。',
    ),
    2,
    [0.05, 0.075, 0.1, 0.125, 0.2, 0.25, 0.5, 0.75, 1.0],
    { label: t('Second coefficient', '第二系数'), tex: String.raw`1/@x`, compute: (x) => 1 / x },
    {
      label: t('Squared norm', '范数平方'),
      tex: String.raw`1+@a^2`,
      compute: (_x, a) => 1 + a ** 2,
    },
    {
      label: t('Fit norm', '拟合范数'),
      tex: String.raw`\sqrt{@b}`,
      compute: (_x, _a, b) => Math.sqrt(b),
    },
  ),
} satisfies Review;
