import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'xgboost',
  edition: 'KDD 2016 · arXiv 1603.02754v3',
  fullText: 'https://arxiv.org/pdf/1603.02754v3',
  question: t('When is an extra branch worth the cost?', '多长一根树枝，什么时候划算？'),
  baseline: t(
    'A split always gives a tree more room to fit its training examples. XGBoost asks whether the predicted reduction in loss can pay for an extra leaf. It also organizes feature values so a machine can test many candidate thresholds without repeatedly rearranging the entire table.',
    '多一次分裂总能给树更多拟合训练样本的空间。XGBoost 问的是，预计减少的损失值不值得多添一个叶子。它还组织特征值，让机器可以检查许多候选阈值而无需反复重排整张表。',
  ),
  mechanism: t(
    'Approximate the loss for the next tree by a quadratic around current predictions. Sum first derivatives G and second derivatives H within a proposed leaf. Penalize its weight w by λw²/2 and charge γ per leaf. For positive H + λ the quadratic has an explicit minimum. The split score subtracts the parent benefit and the extra leaf charge from the two child benefits.',
    '在现有预测附近用二次式近似下一棵树的损失。在候选叶内累加一阶导 G 与二阶导 H。权重 w 受 λw²/2 惩罚，每叶另收 γ。H + λ 为正时二次式有显式最小点。分裂分数从两个子叶的收益中扣去父叶收益与新增叶子费用。',
  ),
  formula: String.raw`\begin{aligned}w^*&=-G/(H+\lambda),\qquad S(G,H)=\frac{G^2}{H+\lambda}\\{\rm gain}&=\tfrac12[S(G_L,H_L)+S(G_R,H_R)\\&\qquad-S(G_L+G_R,H_L+H_R)]-\gamma\end{aligned}`,
  walk: t(
    'Let G values be 4 and −4, H values both 3, λ = 1 and γ = 1. The parent gradient cancels. The children prefer weights −1 and 1. Their combined benefit is 4 before the charge, leaving gain 3. Increasing λ to 13 reduces that gain to zero.',
    '取 G 为 4 和 −4，两项 H 都是 3，λ = 1、γ = 1。父叶梯度抵消。子叶偏好权重 −1 和 1。扣费前总收益为 4，扣后增益为 3。让 λ 升到 13，增益就归零。',
  ),
  experiment: t(
    'Table 3 compares exact greedy implementations over 500 trees on Higgs-1M. The test areas under the ROC curve for XGBoost and scikit-learn are 0.8304 and 0.8302. R.gbm has 0.6224, making its similar training time a poor proxy for equivalent predictions.',
    '表 3 在 Higgs-1M 上用 500 棵树比较精确贪心实现。XGBoost 与 scikit-learn 的测试 ROC 曲线下面积为 0.8304 和 0.8302。R.gbm 为 0.6224，因此即使训练时间相近，也难说预测等价。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How long did one tree take on Higgs-1M?', 'Higgs-1M 上一棵树要多久？'),
    metric: t('Seconds per tree', '每棵树耗时（秒）'),
    unit: ' s',
    precision: 4,
    direction: 'lower',
    rows: [
      [t('scikit-learn', 'scikit-learn'), 28.51],
      [t('R.gbm', 'R.gbm'), 1.032],
      [t('XGBoost', 'XGBoost'), 0.6841],
    ],
    pair: [0, 2],
    at: t(
      'Table 3, Higgs-1M, exact greedy runs, time per tree',
      '表 3，Higgs-1M，精确贪心运行，每棵树耗时',
    ),
  },
  interpretation: t(
    'The first and last times differ by a factor of about 41.7 under this setup. On the separate ranking experiment XGBoost takes 0.826 seconds per tree against 2.576 for pGBRT, but NDCG@10 is slightly lower, 0.7892 against 0.7915.',
    '这一设置下首尾耗时相差约 41.7 倍。另一个排序实验中，XGBoost 每树 0.826 秒，pGBRT 为 2.576 秒，但前十位的 NDCG 略低，0.7892 对 0.7915。',
  ),
  caveat: t(
    'The score is a local approximation and a greedy split can miss a better full tree. Cache layout, sparsity and disk traffic can dominate runtime. Historical implementation timings need a new measurement on the target machine.',
    '分数是局部近似，贪心划分可能错过更好的整树。缓存布局、稀疏度和磁盘传输都可能主导耗时。旧实现的计时需要在目标机器上重新测量。',
  ),
  next: {
    title: 'Greedy function approximation: A gradient boosting machine',
    url: 'https://jerryfriedman.su.domains/ftp/trebst.pdf',
    guide: 'greedy-function-approximation',
    where: t(
      'Gradient boosting, the negative-gradient fitting algorithm',
      '梯度提升，负梯度拟合算法',
    ),
    lesson: t(
      'Compare fitting first-order pseudo-residuals with carrying a curvature sum into each leaf. Identify what happens to an otherwise identical gradient when curvature doubles.',
      '比较拟合一阶伪残差与在叶内还保留曲率和。观察曲率翻倍时同样的梯度会怎样变化。',
    ),
  },
  checks: [
    [
      t(
        'Why can a zero parent gradient hide a useful split?',
        '父叶梯度为零为什么仍可能值得分裂？',
      ),
      t(
        'Opposite errors can cancel in a single leaf. Two children can correct them in opposite directions.',
        '相反误差在单个叶里可以抵消。两个子叶能分别朝相反方向修正。',
      ),
    ],
    [
      t('What if γ exceeds the unpenalized split benefit?', '若 γ 超过扣叶子费之前的分裂收益呢？'),
      t(
        'The gain becomes negative. This candidate split does not pay for its additional leaf.',
        '增益变负。这个候选划分的收益不够支付新增叶子的代价。',
      ),
    ],
  ],
  locations: t(
    'Section 2 on regularized learning, Section 4 on system design, Tables 3–4 on p. 8 and Figure 12.',
    '第 2 节正则化学习、第 4 节系统设计、第 8 页表 3–4 和图 12。',
  ),
  model: trace(
    'system',
    t('When does regularization cancel this split?', '正则化何时抵消这次分裂？'),
    t('Penalty λ', '惩罚 λ'),
    t(
      'Use gradients 4 and −4 with curvature 3 per child. The parent score is zero. Charge one for the additional leaf and vary λ.',
      '梯度为 4 和 −4，各子叶曲率为 3。父叶分数为零。额外叶子收费一，改变 λ。',
    ),
    2,
    [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 7.0, 9.0, 11.0, 13.0, 15.0, 17.0],
    { label: t('Damped curvature', '加惩罚后曲率'), tex: String.raw`3+@x`, compute: (x) => 3 + x },
    {
      label: t('Two-child benefit', '两子叶收益'),
      tex: String.raw`16/@a`,
      compute: (_x, a) => 16 / a,
    },
    { label: t('Net gain', '净增益'), tex: String.raw`@b-1`, compute: (_x, _a, b) => b - 1 },
  ),
} satisfies Review;
