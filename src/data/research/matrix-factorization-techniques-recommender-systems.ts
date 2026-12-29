import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'matrix-factorization-techniques-recommender-systems',
  edition: 'IEEE Computer 2009',
  question: t(
    'Is a four-star review equally enthusiastic from every viewer?',
    '每个人打四星都表示同样喜欢吗？',
  ),
  baseline: t(
    'A viewer who rarely gives more than three stars may be delighted with a four. Another gives almost every film a five. A recommender should separate this grading habit, a film’s general popularity and the extra match between a viewer and a title.',
    '一位很少打到三星以上的观众给四星，可能已经非常喜欢。另一位几乎部部都给五星。推荐器要分开评分习惯、影片普遍受欢迎的程度和这位观众与这部片之间的额外契合。',
  ),
  mechanism: t(
    'For an observed rating r use a global mean μ, a user offset bᵤ and an item offset bᵢ. Learn short vectors p and q so their dot product predicts what remains. Fit only observed entries Ω. Penalize large parameters to reduce overfitting. A missing rating is not an observed zero.',
    '对已观测评分 r，使用全局均值 μ、用户偏移 bᵤ 和物品偏移 bᵢ。学习短向量 p 与 q，用点积预测余下部分。只拟合已观测集合 Ω。惩罚过大参数以减少过拟合。缺失评分不能当作实际的零分。',
  ),
  formula: String.raw`\begin{aligned}\hat r_{ui}&=\mu+b_u+b_i+p_u^\top q_i\\L&=\sum_{(u,i)\in\Omega}(r_{ui}-\hat r_{ui})^2+\lambda\|\Theta\|^2\\{\rm RMSE}&=\sqrt{\frac1{|T|}\sum_{(u,i)\in T}(r_{ui}-\hat r_{ui})^2}\end{aligned}`,
  walk: t(
    'With mean 3.5, a strict viewer offset −0.4 and a popular film offset +0.3, the baseline is 3.4. Let p = (1,0.5) and q = (0.6,−0.2). The interaction adds 0.5, making 3.9. If the actual rating is 4, the squared residual is 0.01.',
    '均分 3.5，严格观众偏移 −0.4，热门影片偏移 +0.3，基线为 3.4。设 p = (1,0.5)、q = (0.6,−0.2)。交互加 0.5，得到 3.9。若实际评分是 4，残差平方为 0.01。',
  ),
  experiment: t(
    'This article surveys methods developed around the Netflix Prize, with over 100 million ratings. Figure 4 compares four factorization variants at different factor counts, adding information such as implicit feedback and time effects. Evaluation measures root mean squared error on held-out ratings T.',
    '文章回顾围绕 Netflix 大奖发展的方法，数据有超过 1 亿条评分。图 4 比较不同因子数下的四个分解变体，引入隐式反馈和时间效应等信息。评测采用留出评分 T 上的均方根误差。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How large was the prize target gap?', '大奖要求缩小多少误差？'),
    metric: t('Netflix rating RMSE', 'Netflix 评分均方根误差'),
    unit: '',
    precision: 4,
    direction: 'lower',
    rows: [
      [t('Netflix reference', 'Netflix 参照'), 0.9514],
      [t('Prize target', '大奖门槛'), 0.8563],
    ],
    pair: [0, 1],
    at: t(
      'Figure 4 caption. The second number is a required threshold, not an achieved model score.',
      '图 4 图注。第二项是要求达到的门槛，并非某个模型的实测成绩。',
    ),
  },
  interpretation: t(
    'The gap is 0.0951 rating units, approximately 10% of the reference RMSE. The curves in this figure improve on the reference but still sit above the target. This is a historical snapshot of the article’s comparison.',
    '差距为 0.0951 个评分单位，约为参照 RMSE 的 10%。该图曲线优于参照，却仍在门槛之上。这里说的是文章比较时的历史快照。',
  ),
  caveat: t(
    'A new item with no ratings has little evidence for a factor vector. Users choose which items to rate, so missingness can be informative. A better rating estimate can still leave the top recommendations unchanged.',
    '没有评分的新品很难估出因子向量。用户自行选择评价哪些物品，所以缺失本身也可能包含信息。评分估计更好，排在前面的推荐却未必改变。',
  ),
  next: {
    title: 'Item-Based Collaborative Filtering Recommendation Algorithms',
    url: 'https://files.grouplens.org/papers/www10_sarwar.pdf',
    guide: 'item-based-collaborative-filtering-recommendation',
    where: t(
      'Item-based collaborative filtering, adjusted cosine in Section 3',
      '基于物品的协同过滤，第 3 节调整余弦',
    ),
    lesson: t(
      'Compare a learned dot product with a similarity calculated from users who rated both items. Inspect what each needs before it can say anything about a new film.',
      '对照学习的点积与从共同评分用户算出的相似度。考察两者在能评价一部新片之前各需要什么。',
    ),
  },
  checks: [
    [
      t(
        'If the viewer rates every film one star lower, which parameter can capture that pattern?',
        '若观众给所有影片都少打一星，哪个参数能捕捉这种模式？',
      ),
      t(
        'The user bias can shift all predictions for that user together, subject to the regularization strength.',
        '用户偏置可一起移动该用户的全部预测，幅度受正则强度影响。',
      ),
    ],
    [
      t('Do the first two latent coordinates have unique names?', '前两个潜在坐标有唯一的名称吗？'),
      t(
        'A common orthogonal rotation preserves every dot product. Different axes can describe identical predictions.',
        '同时做相同的正交旋转会保留全部点积。不同坐标轴可以描述完全相同的预测。',
      ),
    ],
  ],
  locations: t(
    'Observed-entry factorization, bias terms, Netflix Prize discussion and Figure 4 on p. 7.',
    '已观测项分解、偏置项、Netflix 大奖讨论与第 7 页图 4。',
  ),
  model: trace(
    'system',
    t('What does a stricter viewer do to the estimate?', '更严格的观众会怎样改变估计？'),
    t('Viewer offset', '观众偏移'),
    t(
      'Keep μ = 3.5, movie offset 0.3 and vectors (1,0.5) and (0.6,−0.2). Change only the user offset. Use the unrounded prediction.',
      '固定 μ = 3.5、影片偏移 0.3，向量为 (1,0.5) 与 (0.6,−0.2)。只改用户偏移。使用未取整预测。',
    ),
    5,
    [-1.5, -1.2, -1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6],
    {
      label: t('Bias baseline', '偏置基线'),
      tex: String.raw`3.5+0.3+@x`,
      compute: (x) => 3.5 + 0.3 + x,
    },
    {
      label: t('Interaction', '交互项'),
      tex: String.raw`1\cdot0.6-0.5\cdot0.2`,
      compute: (_x, _a) => 1 * 0.6 - 0.5 * 0.2,
    },
    { label: t('Prediction', '预测'), tex: String.raw`@a+@b`, compute: (_x, a, b) => a + b },
  ),
} satisfies Review;
