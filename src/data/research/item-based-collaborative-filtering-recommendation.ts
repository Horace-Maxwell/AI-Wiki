import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'item-based-collaborative-filtering-recommendation',
  edition: 'WWW 2001',
  question: t(
    'Why compare films to films before a viewer even arrives?',
    '为什么用户还没来，就先把影片互相比较？',
  ),
  baseline: t(
    'A viewer rates two movies and asks for a third. Finding similar viewers afresh can be expensive. Item-based collaborative filtering builds a reusable list of related movies first. At request time the system looks for films on that list that the current viewer has already rated.',
    '观众给两部电影打过分，想知道第三部如何。每次现找相似观众可能很费时。基于物品的协同过滤先为影片建立可复用的相似列表。请求到来时，再找这位观众在列表里评过哪些片。',
  ),
  mechanism: t(
    'For each pair use the viewers U who rated both. Subtract each viewer’s personal mean before computing adjusted cosine similarity s. To predict an item rating, select neighbors N rated by the target user, multiply ratings by similarities and divide by the sum of absolute weights. If that sum is zero the system needs a fallback.',
    '每对影片只看都评过的观众集合 U。先减去每位观众自己的均分，再算调整余弦相似度 s。预测某项评分时，选目标用户已评过的邻居 N，将评分乘相似度，再除以权重绝对值之和。若分母为零，系统需要回退方法。',
  ),
  formula: String.raw`\begin{aligned}d_{ui}&=r_{ui}-\bar r_u\\s_{ij}&=\frac{\sum_{u\in U}d_{ui}d_{uj}}{\sqrt{\sum_{u\in U}d_{ui}^2}\sqrt{\sum_{u\in U}d_{uj}^2}}\\\hat r_{ui}&=\frac{\sum_{j\in N}s_{ij}r_{uj}}{\sum_{j\in N}|s_{ij}|}\end{aligned}`,
  walk: t(
    'Two neighbors have ratings 5 and 2 and similarities 0.8 and 0.2. Their contributions are 4 and 0.4. The weights sum to 1, producing 4.4. With equal positive weights the prediction would be 3.5. The centering step belongs to the similarity calculation.',
    '两个邻居评分为 5 和 2，相似度为 0.8 与 0.2。分别贡献 4 和 0.4。权重和为 1，预测为 4.4。若用相等正权重，预测为 3.5。前面居中这一步用于计算相似度。',
  ),
  experiment: t(
    'Figure 4 compares adjusted cosine, raw cosine and correlation on the movie data. The authors choose adjusted cosine. In the quality comparison with neighborhood size 60 the item method’s mean absolute error (MAE) is 0.726 against 0.732 for the user method. A separate experiment limits how many item similarities are stored.',
    '图 4 在电影数据上比较调整余弦、原始余弦和相关系数，作者选用调整余弦。质量实验中邻域大小为 60 时，物品方法平均绝对误差（MAE）为 0.726，用户方法为 0.732。另一实验限制每个物品存多少相似度。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much error does a short stored list add?', '只存一张短表要多付多少误差？'),
    metric: t('Movie rating MAE', '电影评分平均绝对误差'),
    unit: '',
    precision: 3,
    direction: 'lower',
    rows: [
      [t('25 stored', '存 25 项'), 0.754],
      [t('50 stored', '存 50 项'), 0.738],
      [t('Full list', '完整列表'), 0.726],
    ],
    pair: [0, 2],
    at: t(
      'Section 4.4 beside Figure 7, training fraction x = 0.8, stored model size',
      '第 4.4 节图 7 旁，训练比例 x = 0.8，改变存储模型大小',
    ),
  },
  interpretation: t(
    'Growing the stored list from 25 to 50 cuts MAE by 0.016. Moving from 50 to the full list saves another 0.012. Model size sets the candidate pool. The prediction neighborhood is selected from that pool.',
    '存储列表从 25 增到 50，MAE 降低 0.016。从 50 增到完整列表又降低 0.012。模型大小决定候选池，预测邻域从池中选择。',
  ),
  caveat: t(
    'A high similarity estimated from two common viewers may be fragile. New items can lack shared ratings. This movie-rating experiment does not test whether users preferred the resulting recommendation lists.',
    '只有两位共同观众时，高相似度可能很不稳。新品也可能缺少共同评分。这项电影评分实验没有检验用户是否更喜欢最终推荐列表。',
  ),
  next: {
    title: 'Matrix Factorization Techniques for Recommender Systems',
    url: 'https://www.stat.osu.edu/~dmsl/Koren_2009.pdf',
    guide: 'matrix-factorization-techniques-recommender-systems',
    where: t(
      'Matrix Factorization Techniques, bias and latent factor terms',
      '矩阵分解技术，偏置与潜因子项',
    ),
    lesson: t(
      'Item neighborhoods summarize pairwise evidence directly. Factorization learns lower-dimensional vectors from many observed entries. Compare the information used when two films share few raters.',
      '物品邻域直接汇总两两证据。矩阵分解从许多已观测条目学习低维向量。可比较两部影片很少有共同评分者时，各自使用什么信息。',
    ),
  },
  checks: [
    [
      t('Whose average is subtracted in adjusted cosine?', '调整余弦减去谁的平均分？'),
      t(
        'Each common viewer’s own mean rating, which reduces the effect of generous or strict personal scales.',
        '每位共同观众自己的评分均值，以减轻个人打分宽严的影响。',
      ),
    ],
    [
      t('What if both movies have zero centered variation?', '若两部影片居中后都没有变化呢？'),
      t(
        'The denominator vanishes. Use a fallback or exclude that pair. A numeric similarity requires nonzero norms.',
        '分母为零。应回退或排除该对。要计算数值相似度，范数必须非零。',
      ),
    ],
  ],
  locations: t(
    'Sections 3 and 4.3.1, the quality comparison on PDF pp. 7–8 and Section 4.4 beside Figure 7.',
    '第 3 节与第 4.3.1 节、PDF 第 7–8 页质量比较及图 7 旁第 4.4 节。',
  ),
  model: trace(
    'system',
    t('What if the five-star film is a closer neighbor?', '五星影片更相似会怎样？'),
    t('First similarity', '第一项相似度'),
    t(
      'Ratings are 5 and 2. Keep the second similarity at 0.2 and vary the first. Use nonnegative similarities and the weighted-sum predictor.',
      '评分为 5 和 2。第二项相似度固定为 0.2，调第一项。使用非负相似度与加权和预测器。',
    ),
    8,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
    {
      label: t('Weighted ratings', '加权评分'),
      tex: String.raw`5\cdot @x+0.4`,
      compute: (x) => 5 * x + 0.4,
    },
    { label: t('Weight sum', '权重和'), tex: String.raw`@x+0.2`, compute: (x, _a) => x + 0.2 },
    {
      label: t('Prediction', '预测'),
      tex: String.raw`\frac{@a}{@b}`,
      compute: (_x, a, b) => a / b,
    },
  ),
} satisfies Review;
