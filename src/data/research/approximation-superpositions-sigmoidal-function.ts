import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'approximation-superpositions-sigmoidal-function',
  edition: 'Mathematics of Control, Signals, and Systems 1989',
  question: t(
    'If one hidden layer can approximate any continuous function, why build deeper networks?',
    '一层隐层就能逼近任何连续函数，为什么还要建深网？',
  ),
  baseline: t(
    'An existence theorem answers whether enough units could do the job. It leaves two practical questions open. How many units count as enough, and will training find them? Cybenko’s result is precise because it puts those quantifiers in a particular order.',
    '存在性定理回答单元足够多时能不能做到。它留下两个实际问题。到底要多少个单元，训练又找不找得到？理解 Cybenko 结论的关键在于量词的次序。',
  ),
  mechanism: t(
    'Fix a continuous sigmoidal function σ whose two limits at negative and positive infinity are 0 and 1. On the unit cube choose a continuous target f and a positive tolerance ε. Some finite width m and real coefficients then give a sum of shifted, scaled ridge functions within ε everywhere. The width and weights may depend on both f and ε.',
    '固定连续的 S 形函数 σ，在负无穷与正无穷的极限分别为 0 和 1。在单位立方体上选连续目标 f 和正容差 ε。此时存在有限宽度 m 和实系数，让若干经平移与缩放的脊函数之和处处相差不到 ε。宽度和权重都可依赖 f 与 ε。',
  ),
  formula: String.raw`\begin{aligned}G(x)&=\sum_{j=1}^m a_j\sigma(w_j^\top x+b_j)\\\forall f\in C([0,1]^n),\ \forall\epsilon>0,\quad&\exists G:\ \sup_{x\in[0,1]^n}|f(x)-G(x)|<\epsilon\end{aligned}`,
  walk: t(
    'Try one logistic unit σ(k(x − 0.5)) against a step that equals 1 at and above 0.5. For k = 8 its value at 0.75 is about 0.881. At the boundary it stays at 0.5 for every slope. The discontinuous step falls outside the uniform theorem.',
    '试用一个逻辑函数单元 σ(k(x − 0.5)) 逼近在 0.5 及以上为 1 的阶跃。k = 8 时，0.75 处约为 0.881。在边界处无论斜率多大，值都为 0.5。不连续的阶跃不属于一致逼近定理的适用范围。',
  ),
  experiment: t(
    'The proof assumes these sums are not dense. Hahn–Banach separation would then give a nonzero continuous linear functional vanishing on them. Riesz representation writes it as integration against a signed measure. Lemma 1 shows that a measure annihilating every such sigmoid must vanish. The contradiction proves density.',
    '证明先假设这些和不稠密。由 Hahn–Banach 分离可得到一个非零连续线性泛函，在这些和上取零。Riesz 表示将它写为对有符号测度的积分。引理 1 说明让所有这类 S 形单元积分为零的测度只能是零。矛盾证明稠密性。',
  ),
  comparison: {
    kind: 'example',
    title: t('How fast does error shrink away from the jump?', '离开跳点后误差缩小得多快？'),
    metric: t('Absolute error at x = 0.75', 'x = 0.75 处绝对误差'),
    unit: '',
    precision: 6,
    direction: 'lower',
    rows: [
      [t('k = 1', 'k = 1'), 0.437823],
      [t('k = 4', 'k = 4'), 0.268941],
      [t('k = 8', 'k = 8'), 0.119203],
      [t('k = 16', 'k = 16'), 0.017986],
    ],
    pair: [0, 3],
    at: t(
      'Logistic example at distance 0.25 from the threshold, target 1',
      '逻辑函数示例，距阈值 0.25，目标为 1',
    ),
  },
  interpretation: t(
    'The error at one fixed point shrinks with slope. The error at the jump remains 0.5. Theorem 3 deals with decision functions by allowing an exceptional set of small measure. That is a different error criterion.',
    '一个固定位置的误差会随斜率增大而缩小，跳点误差却保持 0.5。定理 3 处理决策函数时，允许一个测度很小的例外集合。它用的是另一种误差准则。',
  ),
  caveat: t(
    'The proof supplies no training algorithm or useful bound on the required number of units. Approximation on a compact domain also leaves behavior outside the cube unspecified.',
    '证明没有给出训练算法或实用的单元数量界。紧域上的逼近也没有规定立方体以外的行为。',
  ),
  next: {
    title: 'Reconciling modern machine learning practice and the bias-variance trade-off',
    url: 'https://arxiv.org/pdf/1812.11118v2',
    guide: 'reconciling-modern-machine-learning-practice',
    where: t(
      'Double descent, the interpolation threshold and test risk',
      '双下降，插值阈值与测试风险',
    ),
    lesson: t(
      'Separate representing a target, fitting observed samples and predicting unseen inputs. The double descent experiments measure the last two questions under a chosen learning procedure.',
      '将表示目标、拟合观测样本、预测未见输入分开。双下降实验在选定学习流程下考察后两个问题。',
    ),
  },
  checks: [
    [
      t(
        'Can a sequence of continuous networks converge uniformly to the step?',
        '连续网络序列能一致收敛到阶跃吗？',
      ),
      t(
        'A uniform limit of continuous functions is continuous. The step fails that necessary condition.',
        '连续函数的一致极限仍连续。阶跃不满足这个必要条件。',
      ),
    ],
    [
      t(
        'Does one fixed finite width have to work for every tolerance?',
        '同一个固定有限宽度必须满足所有容差吗？',
      ),
      t(
        'The theorem chooses a network after the target and tolerance. Reversing those quantifiers would make a stronger claim.',
        '定理在给定目标与容差之后再选网络。交换量词会提出更强的断言。',
      ),
    ],
  ],
  locations: t(
    'Theorem 1 on PDF p. 4, Lemma 1, Theorems 2–3 on pp. 6–7 and Section 5.',
    'PDF 第 4 页定理 1、引理 1、第 6–7 页定理 2–3 与第 5 节。',
  ),
  model: trace(
    'proof',
    t('Where does a steep sigmoid still miss the step?', '陡峭的 S 形函数还会在哪里偏离阶跃？'),
    t('Position x', '位置 x'),
    t(
      'Use slope 16. Approach the boundary from the right, where the target is always 1. Compare the boundary error with the plotted point at 0.75.',
      '斜率取 16。从目标恒为 1 的右侧靠近边界。比较边界误差与图中 0.75 处的误差。',
    ),
    7,
    [0.5, 0.51, 0.525, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.9, 1.0],
    {
      label: t('Scaled distance', '缩放距离'),
      tex: String.raw`16(@x-0.5)`,
      compute: (x) => 16 * (x - 0.5),
    },
    {
      label: t('Sigmoid', '逻辑函数'),
      tex: String.raw`\frac1{1+\exp(-@a)}`,
      compute: (_x, a) => 1 / (1 + Math.exp(-a)),
    },
    {
      label: t('Pointwise error', '逐点误差'),
      tex: String.raw`1-@b`,
      compute: (_x, _a, b) => 1 - b,
    },
  ),
} satisfies Review;
