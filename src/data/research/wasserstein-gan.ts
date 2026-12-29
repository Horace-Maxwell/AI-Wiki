import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'wasserstein-gan',
  edition: 'ICML 2017 · arXiv 1701.07875v3',
  question: t(
    'How far apart are two distributions that never overlap?',
    '两个毫不重叠的分布到底隔多远？',
  ),
  baseline: t(
    'Draw a vertical line of unit length and slide a copy a millimeter to the right. A classifier can separate the lines perfectly. Slide the copy a meter away and classification is still perfect. Transport cost can distinguish the two displacements.',
    '画一条单位长的竖线，把副本向右挪一毫米。分类器能完美区分两条线。挪开一米也照样能完美分类。搬运成本却能区分这两种位移。',
  ),
  mechanism: t(
    'The Wasserstein distance minimizes average travel over all couplings γ that preserve both marginal distributions. Its dual maximizes a difference of mean scores over functions f whose output changes by at most the input distance. A critic approximates this function with real scores. It has no final probability sigmoid.',
    'Wasserstein 距离在保持两端边缘分布的所有配对 γ 中，寻找平均移动距离最小的方案。对偶形式改为最大化平均打分差，函数 f 的输出变化不能超过输入距离。评论器用实数打分近似这个函数，末端没有把分数压成概率的 sigmoid。',
  ),
  formula: String.raw`\begin{aligned}W_1(P,Q)&=\inf_{\gamma\in\Pi(P,Q)}\mathbb E_\gamma\|X-Y\|\\&=\sup_{\|f\|_{\rm Lip}\le1}(\mathbb E_P f-\mathbb E_Q f)\end{aligned}`,
  walk: t(
    'Take a uniform height Z and points (0,Z) and (θ,Z). Every pairing must cross at least the horizontal gap, so the mean cost is at least the absolute value of θ. Matching equal heights attains that bound. For θ = −0.4 the distance is 0.4 and its derivative is −1. At zero the absolute value has a corner.',
    '均匀抽高度 Z，取点 (0,Z) 与 (θ,Z)。任何配对都得跨过水平间距，故平均成本至少是 θ 的绝对值。按相同高度配对正好达到下界。θ = −0.4 时距离为 0.4，导数为 −1。零点是绝对值函数的折角。',
  ),
  experiment: t(
    'Algorithm 1 uses RMSProp, a default batch of 64, a weight clipping limit of 0.01 and five critic updates per generator update. The paper compares training curves and generated 64 × 64 LSUN bedroom images with DCGAN-style baselines. Figure 3 shows falling critic gaps alongside improving samples for working runs. It does not report a universal image-quality scale.',
    '算法 1 用 RMSProp，默认每批 64，权重截断界为 0.01，每次生成器更新配五次评论器更新。作者用 64 × 64 的 LSUN 卧室图片，对照 DCGAN 类基线的训练曲线和样图。图 3 中训练有效的几组，评论器差值下降时样图也改善。这并不是统一的画质标尺。',
  ),
  comparison: {
    kind: 'example',
    title: t('Can the gap detect a tiny sideways shift?', '一点横向移动能被量出来吗？'),
    metric: t('Exact transport distance', '精确搬运距离'),
    unit: '',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('θ = 0', 'θ = 0'), 0.0],
      [t('θ = 0.01', 'θ = 0.01'), 0.01],
      [t('θ = 0.1', 'θ = 0.1'), 0.1],
      [t('θ = 1', 'θ = 1'), 1.0],
    ],
    pair: [0, 3],
    at: t('Example 1, uniform parallel lines, Euclidean cost', '例 1，均匀平行线，欧氏代价'),
  },
  interpretation: t(
    'The optimal coupling gives distance 0.01 for a shift of 0.01. For every nonzero shift the supports are disjoint. A perfect real-versus-generated classifier reports the same success for all three positive shifts.',
    '最优配对在平移 0.01 时给出距离 0.01。只要平移非零，支撑集就不相交。完美的真假分类器对三次正位移都会给出相同的成功率。',
  ),
  caveat: t(
    'Clipping each weight bounds a finite network’s parameters but does not set its Lipschitz constant exactly to 1. Aggressive clipping limits the functions it can express. Losses from differently scaled critics cannot be ranked as exact distances.',
    '逐个截断权重能约束有限网络的参数，却不会把利普希茨常数恰好设成 1。过度截断限制了可表达函数。尺度不同的评论器损失不能当成精确距离直接排名。',
  ),
  next: {
    title: 'Generative Adversarial Nets',
    url: 'https://arxiv.org/pdf/1406.2661v1',
    guide: 'generative-adversarial-nets',
    where: t('Original GAN, Proposition 1 and Theorem 1', '原始 GAN，命题 1 与定理 1'),
    lesson: t(
      'The original discriminator estimates a density ratio. For disjoint supports its best response saturates. The parallel lines show why a distance-sensitive critic can supply a different signal.',
      '原始判别器估计密度比。支撑不相交时最佳判别会饱和。平行线例子说明，感知距离的评论器能给出另一种信号。',
    ),
  },
  checks: [
    [
      t(
        'Could pairing different heights beat the horizontal distance?',
        '让不同高度配对能比水平间距更短吗？',
      ),
      t(
        'No. A vertical difference adds its square under the square root and never shortens the move.',
        '不能。高度差的平方加进根号，距离只会持平或增大。',
      ),
    ],
    [
      t(
        'Does a critic that always returns zero certify identical distributions?',
        '评论器恒为零就能证明两个分布相同吗？',
      ),
      t(
        'No. A constant is admissible but may be far from the supremum. An informative lower bound requires a well-trained critic.',
        '不能。常函数满足约束，却可能离上确界很远。要得到有信息的下界，需要充分训练评论器。',
      ),
    ],
  ],
  locations: t(
    'Example 1, Figure 1, Section 3, Algorithm 1 and Figures 3–6.',
    '例 1、图 1、第 3 节、算法 1 与图 3–6。',
  ),
  model: trace(
    'proof',
    t('How costly is a bad pairing?', '配错高度多走多少路？'),
    t('Horizontal shift θ', '水平位移 θ'),
    t(
      'Compare matching equal heights with matching a uniform height Z to 1 − Z at Z = 0.2. The second path has a vertical gap of 0.6. This is one pair’s cost.',
      '对比等高配对与把均匀高度 Z 配到 1 − Z。取 Z = 0.2，后者高差为 0.6。这里算一对点的代价。',
    ),
    3,
    [-1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
    {
      label: t('Shortest move', '最短移动'),
      tex: String.raw`\lvert @x\rvert`,
      compute: (x) => Math.abs(x),
    },
    {
      label: t('Mismatched move', '错位移动'),
      tex: String.raw`\sqrt{@x^2+0.36}`,
      compute: (x, _a) => Math.sqrt(x * x + 0.36),
    },
    {
      label: t('Extra distance', '多走的距离'),
      tex: String.raw`@b-@a`,
      compute: (_x, a, b) => b - a,
    },
  ),
} satisfies Review;
