import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'decision-theoretic-generalization-line-learning',
  edition: 'Journal of Computer and System Sciences 1997',
  question: t(
    'Can a sequence of slightly useful rules become a strong vote?',
    '一串只比猜测好一点的规则，能投出强有力的一票吗？',
  ),
  baseline: t(
    'A committee may repeat the same mistake if every member sees the same examples with the same importance. AdaBoost increases the relative weight of examples missed by the last rule. Its next member is judged on this changed distribution, so an easy majority cannot keep earning the same credit.',
    '若所有成员用相同权重看相同样本，委员会可能反复犯同一个错。AdaBoost 提高上一条规则判错样本的相对权重。下一位成员在改变后的分布上接受评判，不能一直靠容易的多数类得分。',
  ),
  mechanism: t(
    'Use labels and predictions in {−1,+1}. At round t, normalized example weights D define error ε. For an error strictly between zero and one half, set the vote weight α to half the log odds of success. Multiply the weight of each example by an exponential of its negative signed vote, then normalize by Z. Predict by the sign of the weighted sum.',
    '标签和预测都取 −1 或 +1。第 t 轮由归一化样本权重 D 定义错误率 ε。若错误率严格介于零和一半之间，投票权 α 取正确与错误赔率的对数的一半。每个样本权重乘上带符号票数取负后的指数，再除以 Z 归一化。最终看加权和的符号。',
  ),
  formula: String.raw`\begin{aligned}\epsilon_t&=\sum_iD_t(i)\mathbf1[h_t(x_i)\ne y_i]\\\alpha_t&=\tfrac12\log\frac{1-\epsilon_t}{\epsilon_t}\\D_{t+1}(i)&=\frac{D_t(i)e^{-\alpha_t y_i h_t(x_i)}}{Z_t}\\R_{\rm train}&\le\prod_tZ_t=\prod_t2\sqrt{\epsilon_t(1-\epsilon_t)}\end{aligned}`,
  walk: t(
    'When ε = 0.2, α = log 2. Wrong examples double their unnormalized weights. Correct ones halve theirs. The two groups now each have mass 0.4 before normalization and 0.5 afterwards. The old rule has lost its advantage on the new distribution.',
    'ε = 0.2 时，α = log 2。判错样本的未归一化权重翻倍，判对样本减半。两组归一化前质量各为 0.4，归一化后各为 0.5。旧规则在新分布上已经失去优势。',
  ),
  experiment: t(
    'Theorem 6 bounds the final error on the weighted training examples. Every mistake has a nonpositive signed vote and therefore exponential loss at least one. Expanding the weight updates makes the average exponential loss telescope into the product of normalizers. The later generalization discussion adds assumptions beyond this algebra.',
    '定理 6 给出加权训练样本上最终错误的上界。每次错误的带符号票数非正，所以指数损失至少为一。展开权重更新，平均指数损失就通过连乘消去中间项，化成归一化因子的乘积。后续泛化讨论还需额外假设。',
  ),
  comparison: {
    kind: 'example',
    title: t('How fast can the training bound shrink?', '训练误差界能缩小多快？'),
    metric: t('Upper bound on training error', '训练错误率上界'),
    unit: '%',
    precision: 4,
    direction: 'lower',
    rows: [
      [t('1 round', '1 轮'), 80.0],
      [t('2 rounds', '2 轮'), 64.0],
      [t('5 rounds', '5 轮'), 32.768],
      [t('10 rounds', '10 轮'), 10.7374],
    ],
    pair: [0, 3],
    at: t(
      'Theorem 6, hypothetical weighted error 0.2 at every round, uniform initial weights',
      '定理 6，假设各轮加权错误率均为 0.2，初始等权',
    ),
  },
  interpretation: t(
    'Each factor is 0.8. After ten rounds the bound is about 10.74%. Actual training error can be smaller, including zero. The calculation contains no held-out examples.',
    '每个因子是 0.8。十轮后上界约 10.74%。实际训练错误可以更小，甚至为零。计算中没有留出样本。',
  ),
  caveat: t(
    'A rule with ε = 0.5 contributes no edge. A perfect rule requires a stopping convention because the log odds diverge. Reweighting can concentrate on mislabeled observations. Monitor fresh data separately.',
    'ε = 0.5 的规则没有优势。完美规则使对数赔率发散，需要停止约定。重加权可能集中到错标观测。要另行监控新数据。',
  ),
  next: {
    title: 'Greedy function approximation: A gradient boosting machine',
    url: 'https://jerryfriedman.su.domains/ftp/trebst.pdf',
    guide: 'greedy-function-approximation',
    where: t(
      'Greedy function approximation, gradient boosting algorithm',
      '贪心函数逼近，梯度提升算法',
    ),
    lesson: t(
      'View AdaBoost through exponential loss. Gradient boosting generalizes the idea of adding a learner in a loss-reducing direction by fitting negative gradients for other objectives.',
      '从指数损失看 AdaBoost。梯度提升将沿降低损失的方向增加学习器的想法推广到其他目标，拟合负梯度。',
    ),
  },
  checks: [
    [
      t(
        'Can the same rule with 20% error simply be reused every round?',
        '能一直重复使用原本错误率 20% 的同一规则吗？',
      ),
      t(
        'After the ideal update its weighted error is 50%. The next learner needs an edge under the new weights.',
        '理想更新后它的加权错误率变为 50%。下一条规则得在新权重下仍有优势。',
      ),
    ],
    [
      t('What if one round has error 0.5?', '某一轮错误率为 0.5 会怎样？'),
      t(
        'Its vote is zero and its normalizer is one. It leaves the product bound unchanged.',
        '该轮投票权为零，归一化因子为一，乘积上界不变。',
      ),
    ],
  ],
  locations: t(
    'Figure 2 and Theorem 6 on pp. 14–15, Sections 4.2 and 4.3.',
    '第 14–15 页图 2 与定理 6、第 4.2 与 4.3 节。',
  ),
  model: trace(
    'proof',
    t('How does one round change the next distribution?', '一轮怎样改变下一轮的分布？'),
    t('Weighted error', '加权错误率'),
    t(
      'Let ε be the current weighted error. Inspect the vote, the unnormalized mass of the mistakes and the full normalizer. Include the limiting no-edge case.',
      '令 ε 为当前加权错误率。查看投票权、错误组未归一化质量与完整归一化因子。包含没有优势的极限情况。',
    ),
    5,
    [0.01, 0.025, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5],
    {
      label: t('Vote weight', '投票权'),
      tex: String.raw`\tfrac12\ln\frac{1-@x}{@x}`,
      compute: (x) => 0.5 * Math.log((1 - x) / x),
    },
    {
      label: t('Error mass', '错误组质量'),
      tex: String.raw`@x e^{@a}`,
      compute: (x, a) => x * Math.exp(a),
    },
    {
      label: t('Normalizer', '归一化因子'),
      tex: String.raw`@b+(1-@x)e^{-@a}`,
      compute: (x, a, b) => b + (1 - x) * Math.exp(-a),
    },
  ),
} satisfies Review;
