import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'unified-approach-interpreting-model-predictions',
  edition: 'NIPS 2017 · arXiv 1705.07874v2',
  question: t(
    'Who gets credit for a prediction when two features work together?',
    '两个特征合在一起才起作用，功劳归谁？',
  ),
  baseline: t(
    'A scoring model rewards good lighting and sharp focus. A picture with both gets an extra bonus. Removing either feature can destroy the same bonus, so counting both removal effects in full would spend it twice. SHAP uses the order in which information becomes available to divide the shared gain.',
    '评分模型奖励光线好和对焦准，两者兼备另有加分。去掉任一特征都可能失去同一份加分。若把两个移除效应都全额计入，就会重复计算。SHAP 根据加入信息的不同次序分摊共享增益。',
  ),
  mechanism: t(
    'Define v(S) as the prediction credited to knowing the observed values of subset S. One definition uses the conditional expectation of the model given those features. Average the marginal contribution of feature i over all orders of M features. The factorial weight is the fraction of orders where exactly S comes before i. The baseline plus the attributions recovers the full value.',
    '设 v(S) 为知道特征子集 S 的观测值时赋予的预测。一种定义用给定这些特征的模型条件期望。在 M 个特征的所有排列中，平均特征 i 的边际贡献。阶乘权重就是恰有 S 排在 i 之前的排列比例。基线加上各归因可还原完整值。',
  ),
  formula: String.raw`\begin{aligned}v(S)&=\mathbb E[f(X)\mid X_S=x_S]\\\phi_i&=\sum_{S\subseteq [M]\setminus\{i\}}\frac{|S|!(M-|S|-1)!}{M!}\\&\qquad\cdot[v(S\cup\{i\})-v(S)]\\v([M])&=v(\varnothing)+\sum_i\phi_i\end{aligned}`,
  walk: t(
    'Suppose the four coalition values are 2 with neither feature, 5 with A, 4 with B and 10 with both. A adds 3 when first and 6 when second, so it receives 4.5. B receives 3.5. Adding the baseline 2 recovers 10.',
    '设两个特征都不知道时值为 2，只知 A 为 5，只知 B 为 4，两者都知为 10。A 先加入贡献 3，后加入贡献 6，平均得 4.5。B 得 3.5。再加基线 2，还原 10。',
  ),
  experiment: t(
    'The paper connects additive explanations to local accuracy, missingness and consistency. Figure 3 studies estimation on tree models. Figure 4 compares the most frequent human explanations in two small exercises with 30 and 52 people. Figure 5 uses a masking comparison over 20 images.',
    '论文把加性解释与局部准确性、缺失性、一致性联系起来。图 3 研究树模型上的估计。图 4 将两道小题里最常见的人工解释作比较，参与者分别为 30 人与 52 人。图 5 在 20 张图片上做遮挡比较。',
  ),
  comparison: {
    kind: 'example',
    title: t('How do the two features divide the eight-point gain?', '两个特征怎样分掉八分增益？'),
    metric: t('Attributed score increase', '归因分数增量'),
    unit: '',
    precision: 1,
    direction: 'neutral',
    rows: [
      [t('Feature B', '特征 B'), 3.5],
      [t('Feature A', '特征 A'), 4.5],
    ],
    pair: [0, 1],
    at: t(
      'Two-feature example, coalition scores 2, 5, 4 and 10, equal weight for both orders',
      '两特征示例，子集分数 2、5、4、10，两个次序等权',
    ),
  },
  interpretation: t(
    'Single-feature gains are 3 and 2. The extra 3 from interaction is split equally here. Counting each feature only when it arrives last would allocate 6 and 5, overspending the available gain by 3.',
    '单特征增益为 3 与 2。额外的交互增益 3 在此平分。若两个特征都只看最后加入的情况，就会分出 6 与 5，比实际增益多 3。',
  ),
  caveat: t(
    'Exact enumeration grows exponentially with feature count. Conditional and independent background sampling can define different games for correlated features. A feature receiving credit can be a proxy. Attribution alone cannot establish causal effect.',
    '精确枚举随特征数指数增长。特征相关时，按条件或独立抽背景值可能定义不同的博弈。得到贡献的特征可能只是代理。归因本身不能确定因果效应。',
  ),
  next: {
    title: '“Why Should I Trust You?”: Explaining the Predictions of Any Classifier',
    url: 'https://arxiv.org/pdf/1602.04938v3',
    guide: 'why-should-i-trust-you',
    where: t(
      'LIME, local objective and interpretable representation in Section 3',
      'LIME 第 3 节的局部目标与可解释表示',
    ),
    lesson: t(
      'Kernel SHAP and LIME can both use weighted regression. Compare their definitions of a missing feature, their weights on subsets and the constraints on the fitted explanation.',
      'Kernel SHAP 和 LIME 都能用加权回归。可比较它们怎样定义缺失特征、怎样给特征子集加权、如何约束拟合出的解释。',
    ),
  },
  checks: [
    [
      t('If the full score were 7, what would A receive?', '若完整分数为 7，A 得多少？'),
      t(
        'A would add 3 in either order. The joint bonus vanishes and its attribution is 3.',
        'A 在任一次序都贡献 3。联合加分消失，归因为 3。',
      ),
    ],
    [
      t(
        'Does a positive credit mean increasing the raw feature will improve the score?',
        '正归因意味着提高该特征原值就能涨分吗？',
      ),
      t(
        'Credit compares knowing the observed value with a defined background. It is neither a derivative nor a guaranteed effect of an intervention.',
        '归因比较已知观测值和所选背景。它既不是导数，也不保证干预的效果。',
      ),
    ],
  ],
  locations: t(
    'Properties 1–3, Section 4 on conditional expectations and Figures 3–5 on pp. 8–9.',
    '性质 1–3、第 4 节的条件期望与第 8–9 页图 3–5。',
  ),
  model: trace(
    'experiment',
    t('Which part of the bonus reaches A?', '联合加分有多少给了 A？'),
    t('Joint score', '联合分数'),
    t(
      'Keep baseline 2, A alone 5 and B alone 4. Vary the joint score. Average A’s contributions across its two possible positions.',
      '基线 2、仅 A 为 5、仅 B 为 4。改变联合分数，平均 A 在两个可能位置的贡献。',
    ),
    8,
    [2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0],
    { label: t('A first', 'A 先加入'), tex: String.raw`5-2`, compute: (_x) => 5 - 2 },
    { label: t('A after B', 'A 后加入'), tex: String.raw`@x-4`, compute: (x, _a) => x - 4 },
    {
      label: t('A attribution', 'A 的归因'),
      tex: String.raw`\frac{@a+@b}{2}`,
      compute: (_x, a, b) => (a + b) / 2,
    },
  ),
} satisfies Review;
