import { lesson } from '../../lib/paper-picture';

export default {
  'lines-planes-closest-fit-systems': lesson(
    'normal',
    [
      'Gold is the fixed vertical miss. The perpendicular direction has squared length 1 + m² before normalization.',
      'Divide by @b to turn the normal into a unit vector. This corrects for the line’s tilt.',
      'Blue is the shortest path to the line. Try opposite slopes of equal magnitude. The miss stays the same.',
    ],
    [
      '金色虚线保持固定的竖直误差。垂直于直线的方向在归一化前长度平方为 1 + m²。',
      '除以 @b，把法向量化为单位长度，校正倾角的影响。',
      '蓝段是到直线的最短路径。试一对绝对值相同的正负斜率，垂距不变。',
    ],
  ),
  'nearest-neighbor-pattern-classification': lesson(
    'neighbor',
    [
      'The rows are possible test labels. Always picking the more common label misses the less common share @a.',
      'The columns are independent neighbor labels. Add the blue off-diagonal probabilities to count disagreements.',
      'Subtract the best constant choice here. Both pure neighborhoods and a perfect tie leave zero extra loss.',
    ],
    [
      '两行对应测试标签。总选较常见的标签，就会错过较少见的 @a。',
      '两列是独立的邻居标签。把蓝色非对角格的概率加起来，就是标签不同的概率。',
      '减去这里最佳固定选择的错误率。纯邻域和平局的额外损失都是零。',
    ],
  ),
  'maximum-likelihood-incomplete-data-em': lesson(
    'splitmass',
    [
      'Only the blue fraction of the first group belongs to the hidden category. Its size depends on your initial guess.',
      'Multiplying by 125 gives an expectation. The apparent fraction of a record is an average over possibilities.',
      'The gold ring marks the old guess and blue the update. Near 0.62682 the markers almost coincide.',
    ],
    [
      '第一组里只有蓝色份额属于隐含类别。它的大小取决于初始猜测。',
      '乘以 125 得到期望。记录数中的小数来自对各种可能性取平均。',
      '金环是旧猜测，蓝点是更新值。接近 0.62682 时两点几乎重合。',
    ],
  ),
  'bootstrap-methods': lesson(
    'bootstrap',
    [
      'Pick one record to track. The other @x minus one records all count as a miss on the first draw.',
      'Replacement keeps the miss probability unchanged each time. Multiply it across all @x draws.',
      'One minus the second bar is the chance of appearing. Sum that chance over the @x original records.',
    ],
    [
      '盯住一条记录。第一次抽到其余 @x 减一条中的任何一条都算未中。',
      '放回使每次未中概率不变，把它连乘 @x 次。',
      '一减去第二条的比例就是出现机会。把 @x 条原始记录各自的出现机会相加。',
    ],
  ),
  'theory-learnable': lesson(
    'sample',
    [
      'More candidate rules create more chances for a bad rule to slip through. Taking the logarithm slows the cost increase.',
      'The orange mark is the unrounded sample bound at error tolerance 0.05. A sample count must be an integer.',
      'Round up to the blue mark. The resulting upper bound on failure fits within 1% under the stated assumptions.',
    ],
    [
      '候选规则增多，坏规则蒙混过关的机会也增多。取对数让成本增长放缓。',
      '橙色标记是误差容限 0.05 下未取整的样本界。样本数必须是整数。',
      '向上取到蓝点。在给定假设下，对应的失败概率上界不超过 1%。',
    ],
  ),
  'induction-decision-trees': lesson(
    'split',
    [
      'Move positives from the right child to the left. Each child still contains ten examples.',
      'The children exchange the two proportions. Swapping the labels leaves their entropy unchanged.',
      'Subtract the remaining entropy from the parent’s one bit. A split down the middle teaches us nothing here.',
    ],
    [
      '把正例从右子节点移到左边。两个子节点始终各有十个样本。',
      '左右两边的正负比例对调。交换标签不会改变熵。',
      '用父节点的一比特减去剩余熵。若正例平分到两边，这一刀就没带来信息。',
    ],
  ),
  'support-vector-networks': lesson(
    'hinge',
    [
      'The true label is negative, so flipping the score’s sign gives the margin. The dashed line marks a full margin.',
      'A negative score can still sit too close to zero. Cost disappears only at a score of −1 or below.',
      'Multiplying by two doubles the sloping part and leaves the flat region at zero.',
    ],
    [
      '真实标签为负，因此分数变号就是间隔。虚线标出足够的间隔。',
      '分数为负仍可能太接近零。降到 −1 或更低，成本才会消失。',
      '乘以二把斜坡上的成本翻倍，水平一段仍是零。',
    ],
  ),
  'bagging-predictors': lesson(
    'correlation',
    [
      'The gold diagonal has 25 variances. Blue shows the strength of all 600 ordered off-diagonal terms.',
      'Add the shared covariance terms to the diagonal. At correlation one every prediction carries the same error.',
      'A mean divides by 25, so its variance divides by 625. Only the diagonal contribution shrinks to 1/25 here.',
    ],
    [
      '金色对角线对应 25 个方差。蓝色表示另外 600 个有序非对角项的强度。',
      '把共享协方差项加到对角项。相关系数为一时，各预测带着同样的误差。',
      '均值除以 25，方差就除以 625。这里对角线贡献降到 1/25，还得计入协方差。',
    ],
  ),
  'decision-theoretic-generalization-line-learning': lesson(
    'boost',
    [
      'The more accurate the weak learner, the larger its vote. At error one half it gets no vote.',
      'The mistake group starts as the gold share. Multiplying by the exponential vote raises its unnormalized weight.',
      'Divide that weight by the full normalizer. This binary update assigns half the new mass to the old mistakes.',
    ],
    [
      '弱学习器越准，票重越大。错误率达到一半时票重为零。',
      '错误组初始占金色份额。乘上票重的指数，提高它的未归一化权重。',
      '再除以总归一化量。这次二元更新把新权重的一半分给上轮出错的样本。',
    ],
  ),
  'regression-shrinkage-selection-lasso': lesson(
    'shrink',
    [
      'Read distance from zero before worrying about direction. Both sides face the same unit penalty.',
      'Inside the dashed interval, subtracting one leaves no magnitude to retain.',
      'Restore the original sign only after shrinking. The coefficient remains exactly zero across the middle interval.',
    ],
    [
      '先读离零有多远，再看方向。两边都面对一个单位的惩罚。',
      '在虚线区间内，扣掉一后没有幅度可保留。',
      '先收缩再恢复原符号。中间整段的系数恰好都为零。',
    ],
  ),
  'density-based-algorithm-discovering-clusters': lesson(
    'ball',
    [
      'The ring at 1 counts itself. Radius one reaches both adjacent points at the same time.',
      'The point at 3 enters at radius two. The distant point at 7 waits until radius six.',
      'Subtract the required three. A margin of zero is enough because the neighborhood includes its boundary.',
    ],
    [
      '位置 1 的圆环把自身计入。半径达到一时同时碰到两边的邻点。',
      '半径二时位置 3 进入邻域。远处的 7 要等半径六才会进来。',
      '减去所需的三个。计数差为零就已达标，邻域包含边界。',
    ],
  ),
  'random-forests': lesson(
    'candidates',
    [
      'The upper grid marks @x of 20 possible slots. The unfilled share is the chance a chosen feature misses one draw.',
      'The three node draws are independent in this exercise. Cube the miss probability.',
      'Take the complement to find the chance of consideration. The splitting criterion can still choose another feature.',
    ],
    [
      '上方方格标出 20 个位置中的 @x 个。空白份额是指定特征一次落选的概率。',
      '例子里三个节点独立抽取，所以未入选的概率要取三次方。',
      '取补集得到进入候选的机会。分裂准则仍可能选另一个特征。',
    ],
  ),
  'greedy-function-approximation': lesson(
    'leaf',
    [
      'The gold residual moves while 4 and 2 stay fixed. At −6 all three cancel in the blue mean.',
      'Apply only a quarter of that mean. The sign determines which way the prediction shifts.',
      'The bottom line starts at 6. An extreme third value can make the update point away from both positive residuals.',
    ],
    [
      '金色残差移动，4 和 2 固定。到 −6 时三者在蓝色均值中正好抵消。',
      '只采用均值的四分之一。符号决定预测移动方向。',
      '下方从 6 起步。第三个残差很极端时，更新方向可以背离另外两个正残差。',
    ],
  ),
  'latent-dirichlet-allocation': lesson(
    'posterior',
    [
      'Gold starts as the document’s sports share. The observed word has likelihood 0.02 under sports.',
      'Finance gets the remaining share and a likelihood of 0.12. Both ingredients affect its contribution.',
      'Normalize the two contributions. Even when sports takes 70% of the document, finance is the likelier source of this word.',
    ],
    [
      '金色原本是文档的体育份额。观察到的词在体育主题下似然为 0.02。',
      '金融得到余下的份额，似然为 0.12。两项都影响它的贡献。',
      '把两项归一化。即使体育占文档的 70%，这个词也更可能来自金融主题。',
    ],
  ),
  'visualizing-data-using-t-sne': lesson(
    'pairmap',
    [
      'The blue arc links zero to the moving point. Its weight falls as the point moves farther to the right.',
      'The gold arc starts at one. It stays heavier because its starting point is closer.',
      'Count each pair twice for both directions. The fixed pair between zero and one still contributes to the denominator.',
    ],
    [
      '蓝弧连接零点和移动点。移动点越向右，权重越低。',
      '金弧从一出发。起点更近，所以权重始终更大。',
      '每对点按两个方向各算一次。零与一的固定点对也要计入分母。',
    ],
  ),
  'random-search-hyper-parameter-optimization': lesson(
    'trials',
    [
      'The line joins the chance of at least one hit after successive trials. Gold marks the desired 95%.',
      'The logarithm turns repeated multiplication of miss probabilities into a budget of @b trials before rounding.',
      'Round up to @c trials. One fewer leaves the miss probability above 5% under this model.',
    ],
    [
      '曲线连接每次试验后至少命中一次的概率。金线表示目标 95%。',
      '取对数把未中概率的反复相乘换算成预算，取整前为 @b 次。',
      '向上取整到 @c 次。在这个模型下，少一次就会让未中概率超过 5%。',
    ],
  ),
  xgboost: lesson(
    'penalty',
    [
      'Add the penalty to curvature. Increasing the denominator reduces the reward for opposite child gradients.',
      'The parent gradients cancel. What remains is the two-child benefit before paying for one extra leaf.',
      'The dashed line marks zero net gain. At λ = 13 the benefit exactly pays the extra cost.',
    ],
    [
      '惩罚加到曲率上。分母变大，两个子节点相反的梯度带来的收益就缩小。',
      '父节点梯度相抵。剩下的是两个子节点的收益，还要扣新增叶子的成本。',
      '虚线表示净收益为零。λ = 13 时收益刚好抵掉额外成本。',
    ],
  ),
  'why-should-i-trust-you': lesson(
    'region',
    [
      'The gray point at 0.3 grows with its weight. The observation at 0.95 keeps weight one.',
      'Normalize the weighted sum to get the fitted value when the region is hidden. Blue marks that average.',
      'Subtract the blue estimate from the gold 0.8. Moving the blue point across it reverses the coefficient’s sign.',
    ],
    [
      '0.3 处灰点随权重增大。0.95 处的观测权重始终是一。',
      '加权和归一化，得到区域隐藏时的拟合值。蓝点表示这个平均。',
      '用金色的 0.8 减去蓝点估计值。蓝点越过它，系数就变号。',
    ],
  ),
  'unified-approach-interpreting-model-predictions': lesson(
    'bonus',
    [
      'When A arrives first, it changes the baseline from 2 to 5. Changing the joint score cannot move this row.',
      'When B goes first it has already secured 4. A receives only what the pair adds beyond that.',
      'Both arrival orders are equally likely here. Their midpoint is A’s attribution, including its share of the interaction.',
    ],
    [
      'A 先到时使基线从 2 变为 5。调联合得分不影响这一行。',
      'B 先到已经拿到 4。A 只分到两者合作后在这之上多出的部分。',
      '两种到达顺序在这里等可能。两个贡献的中点就是 A 的归因，含它分到的交互部分。',
    ],
  ),
  'calibration-modern-neural-networks': lesson(
    'ece',
    [
      'The upper strip counts people. Blue carries a 15-point gap per unit of population share.',
      'Gold carries only five points per unit. Equal-sized groups therefore contribute different amounts.',
      'Add the colored lengths in the lower strip. The full scale is 15 points, the largest attainable weighted gap.',
    ],
    [
      '上条表示人群比例。蓝组每单位人口份额带来 15 个百分点差距。',
      '金组每单位只带来五个百分点。同样大的人群贡献并不一样。',
      '把下条两种颜色的长度相加。满刻度是 15 个百分点，即可能的最大加权差距。',
    ],
  ),
  'causal-diagrams-empirical-research': lesson(
    'mix',
    [
      'Blue counts completed easy tasks in the reminder group. Raising the hard share removes some of those easy cases.',
      'Gold adds completed hard tasks. Their completion rate is only 50%, so the total falls as they become more common.',
      'The dashed line marks 72%. At 45% hard tasks the pooled rates tie even though both within-task differences favor reminders.',
    ],
    [
      '蓝色表示提醒组完成的简单任务。提高困难任务占比就会减少这部分。',
      '金色加入完成的难题。它们的完成率只有 50%，占比升高会让总完成率下降。',
      '虚线在 72%。困难任务占 45% 时总体打平，虽然两类任务内部都是提醒组更高。',
    ],
  ),
};
