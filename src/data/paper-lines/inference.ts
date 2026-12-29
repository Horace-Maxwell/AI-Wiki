import type { EquationNotes } from './types';
export default {
  'lines-planes-closest-fit-systems': {
    en: [
      'Subtract the sample mean so the fitted line can pass through the origin in the new coordinates. S collects products of the centered coordinates.',
      'For a unit direction u, the projection and residual form a right triangle. Subtract captured squared length from total squared length to get squared error.',
      'The total stays fixed as the line turns. Minimizing the leftover error therefore means choosing a direction that captures as much as possible.',
    ],
    zh: [
      '减去样本均值后，拟合直线在新坐标中经过原点。S 汇总中心化坐标两两相乘的结果。',
      '方向 u 为单位向量时，投影和残差构成直角三角形。总长度平方减去投影长度平方，就是误差平方。',
      '旋转直线不改变总量。因此，要让剩余误差最小，就要选捕获量最大的方向。',
    ],
  },
  'nearest-neighbor-pattern-classification': {
    en: [
      'At this location η is the chance of class one. Guess the more probable class and the chance of error is the smaller of the two probabilities.',
      'In the binary large-sample limit, the neighbor and test labels can disagree in two orders. Add the probabilities of those two orders.',
      'Average over locations. Concavity turns the average of the quadratic into an upper bound using average Bayes risk. The last inequality loosens it further.',
    ],
    zh: [
      '在这个位置，η 表示第一类的概率。猜概率较高的一类，出错概率就是两个概率中的较小者。',
      '在二分类的大样本极限下，近邻标签和测试标签不一致有两种顺序。把两种概率相加。',
      '再对位置求平均。利用二次式的凹性，可以用平均贝叶斯风险给出上界。最后一步又把上界放宽了。',
    ],
  },
  'maximum-likelihood-incomplete-data-em': {
    en: [
      'Infer the hidden allocation using the old parameter. Freeze those probabilities while scoring a candidate parameter with the complete-data log likelihood.',
      'The observed improvement equals the improvement in Q plus a nonnegative divergence. Under the stated support conditions, raising Q cannot lower the observed likelihood.',
      'For these particular counts, first split the 125 ambiguous cases in expectation. Put that fractional count into both numerator and denominator of the next estimate.',
    ],
    zh: [
      '用旧参数推断隐藏分配。给候选参数计算完整数据对数似然的期望时，把这些概率固定住。',
      '观测对数似然的改进量等于 Q 的改进量加上非负散度。满足给定支撑条件时，提高 Q 不会降低观测似然。',
      '在这组计数中，先把归属不明的 125 例按期望拆开。下一轮估计的分子、分母都要加上这份分数计数。',
    ],
  },
  'bootstrap-methods': {
    en: [
      'Give each observed record mass 1/n. A bootstrap sample draws n times independently from that empirical distribution, so records may repeat.',
      'Calculate the statistic once per resample. Its sample standard deviation across B resamples estimates the standard error of the statistic.',
      'A particular record is missed with probability 1 − 1/n on each draw. Raise that probability to the nth power for a complete miss.',
    ],
    zh: [
      '给每条观测记录 1/n 的权重。从这个经验分布独立抽取 n 次就得到一个自助样本，同一记录可以多次出现。',
      '每份重采样数据计算一次统计量。对 B 个统计量求样本标准差，用来估计这个统计量的标准误。',
      '每抽一次，漏掉某条指定记录的概率是 1 − 1/n。要整轮都漏掉，就把这个概率取 n 次方。',
    ],
  },
  'theory-learnable': {
    en: [
      'A rule with error above ε is unlikely to survive m independent tests. Sum the bound over the finite rule set H to allow for choosing any survivor.',
      'Require the upper bound to be at most δ and take logs. This sufficient sample count assumes the learner can return a consistent rule.',
    ],
    zh: [
      '真实错误率大于 ε 的规则很难通过 m 次独立测试。对有限规则集 H 中各条规则的概率上界求和，覆盖选中任一幸存规则的可能性。',
      '要求上界不超过 δ，再取对数。这个充分样本数假定学习器能返回与训练数据一致的规则。',
    ],
  },
  'induction-decision-trees': {
    en: [
      'Pick a class at random according to its frequency. Its average surprise in bits measures the uncertainty before splitting.',
      'For each attribute value v, weight its child’s remaining uncertainty by its share of examples. Subtract that average from the original entropy.',
      'Divide information gain by the entropy of the branch sizes. A split with just one occupied branch has a zero denominator.',
    ],
    zh: [
      '按频率随机抽取类别。以比特计的平均信息量衡量分裂前的不确定性。',
      '对属性的每个取值 v，按该分支的样本占比加权剩余不确定性。用原始熵减去这个平均值。',
      '用信息增益除以分支占比的熵。如果只有一个非空分支，分母为零，无法相除。',
    ],
  },
  'support-vector-networks': {
    en: [
      'Multiply the decision score by the label, either +1 or −1. A positive margin means the score points to the right class.',
      'The first term penalizes a large weight norm. The second charges even correctly classified points when their margin falls below one.',
      'A kernel compares the new input with training points. Only points with nonzero coefficients contribute to the sum at prediction time.',
    ],
    zh: [
      '决策分数乘标签，标签取 +1 或 −1。间隔为正说明分数指向正确类别。',
      '第一项惩罚过大的权重范数。第二项在间隔小于 1 时收费，即使该点已分对。',
      '核函数比较新输入和训练点。预测时，只有系数非零的训练点对求和有贡献。',
    ],
  },
  'bagging-predictors': {
    en: [
      'Average B numerical predictions trained on resampled data. This line describes regression. For classification the paper also considers voting.',
      'Expanding the variance creates B individual terms and B(B − 1) ordered covariance terms. The denominator is squared because the mean divides by B.',
      'For fixed positive correlation ρ, only the second piece vanishes as more predictors join. Shared error puts a floor under the variance.',
    ],
    zh: [
      '将 B 个用重采样数据训练出的数值预测取平均。这一行讲回归，分类还可以按论文的方法投票。',
      '展开方差，得到 B 个单项和 B(B − 1) 个有序协方差项。均值除以 B，所以方差的分母要平方。',
      '正相关系数 ρ 固定时，增加预测器只能让后一项趋于零。共同的误差使方差存在下限。',
    ],
  },
  'decision-theoretic-generalization-line-learning': {
    en: [
      'Sum the current weights of the misclassified cases. A mistake on a heavy case counts more.',
      'A learner better than chance earns a positive vote. At error one half the log ratio is zero. Perfect classification requires separate handling.',
      'For ±1 labels and predictions, their product is negative on mistakes. Those cases gain relative weight when the vote is positive. Z restores unit mass.',
      'Multiplying the round normalizers bounds training error. A useful weak learner makes its factor smaller than one. This leaves test error open.',
    ],
    zh: [
      '把当前分错样本的权重加起来。权重大，分错一次的影响就大。',
      '优于随机猜测的学习器得到正票权。错误率为一半时，对数比为零。完全分对的情形需要另行处理。',
      '标签和预测均取正负 1。分错时两者乘积为负，正票权让这些样本的相对权重升高。Z 负责重新归一。',
      '把各轮归一化因子相乘得到训练误差上界。有用的弱学习器会让本轮因子小于 1。测试误差还要另查。',
    ],
  },
  'regression-shrinkage-selection-lasso': {
    en: [
      'Fit the response while paying λ per unit of absolute coefficient size. The corner at zero lets some coefficients vanish exactly.',
      'With orthonormal columns the coordinates decouple. Each projection of y onto one column can be treated on its own.',
      'Shrink each projection’s magnitude by λ and stop at zero. Restore the original sign only if something remains.',
    ],
    zh: [
      '拟合响应时，系数绝对值每增加一个单位就要付出 λ 的代价。零点处的折角让部分系数可以恰好为零。',
      '设计矩阵各列正交归一时，坐标彼此解耦。可以分别处理 y 在每一列上的投影。',
      '把每个投影的绝对值减去 λ，最低到零。若还有剩余，再恢复原符号。',
    ],
  },
  'density-based-algorithm-discovering-clusters': {
    en: [
      'Include every data point within radius ε, counting the center itself and points exactly on the boundary.',
      'Compare that neighborhood count with MinPts. Meeting the threshold exactly qualifies the point as a core.',
      'The arrow starts at a core and can reach any neighbor. A border point may receive the arrow without being able to send one back.',
    ],
    zh: [
      '半径 ε 以内的点都算，中心点本身和正好压在边界上的点也算。',
      '把邻域内的点数和 MinPts 比较。恰好达到阈值就成为核心点。',
      '箭头从核心点出发，可以指向任意邻居。边界点能收到箭头，却未必有资格反向连回去。',
    ],
  },
  'random-forests': {
    en: [
      'Count how many trees vote for class c and divide by the number of trees B.',
      'Subtract the strongest rival’s share from the true class share. A positive result gives a strict win for the right class.',
      'Choosing F distinct candidates uniformly from M features gives any named feature a chance F/M of being offered. It can still lose the split.',
    ],
    zh: [
      '数一数投给类别 c 的树有多少，再除以总树数 B。',
      '用真实类别的票数占比减去最强对手的占比。结果为正，说明正确类别严格胜出。',
      '从 M 个特征中均匀选出 F 个不同候选，每个指定特征入围的概率为 F/M。入围后仍可能没被选来分裂。',
    ],
  },
  'greedy-function-approximation': {
    en: [
      'Differentiate the loss with respect to the current prediction at each example. Reverse the sign to get a direction that locally lowers loss.',
      'Fit a learner to those directions. Holding its predictions fixed, find a multiplier that minimizes loss along that direction.',
      'Add a shrunken version of the fitted correction to the previous predictor. The learning rate ν controls how much survives.',
    ],
    zh: [
      '逐个样本对当前预测值求损失导数，再把符号反过来，得到局部降低损失的方向。',
      '用弱学习器拟合这些方向。固定它给出的预测，再找一个乘数，让沿该方向的损失最小。',
      '把拟合出的修正量缩小后加到原预测器上。学习率 ν 决定保留多少。',
    ],
  },
  'latent-dirichlet-allocation': {
    en: [
      'Draw one mixture of topics θ for the document. At each word position draw a topic from that same mixture.',
      'A word may come from any topic. Multiply each topic share by that topic’s probability of emitting v and add the alternatives.',
      'Multiply position probabilities given θ, then integrate over θ once for the entire document. This shared draw links the words.',
    ],
    zh: [
      '先给整篇文档抽一组主题比例 θ。再按同一组比例，为每个词位抽一个主题。',
      '一个词可能来自任意主题。把各主题占比乘以该主题给出词 v 的概率，再把各项相加。',
      '给定 θ 时各词位的概率相乘，最后对整篇文档的 θ 积分一次。共享的这次抽样把词位联系起来。',
    ],
  },
  'visualizing-data-using-t-sne': {
    en: [
      'Average the two directions of neighborhood similarity and divide by the number of points. This makes each pair symmetric.',
      'In the map, a larger squared distance reduces the pair’s weight. Changing one point also changes the denominator shared by all ordered pairs.',
      'A large original similarity with a tiny mapped probability costs heavily. The objective prioritizes keeping strong neighbors close.',
    ],
    zh: [
      '把两个方向的邻近概率取平均，再除以点数。这样同一对点换个顺序，数值仍相同。',
      '在图上，距离平方增大，点对权重就降低。移动一个点还会改变全部有序点对共用的分母。',
      '原来的相似度很大、映射后的概率却很小时，代价很高。因此目标函数尤其在意保住强近邻。',
    ],
  },
  'random-search-hyper-parameter-optimization': {
    en: [
      'A single trial misses the good region with probability 1 − q. Multiply for B independent misses, then take the complement.',
      'To reach confidence c, take logs and divide by a negative log miss probability, reversing the inequality. Round the required count up.',
    ],
    zh: [
      '单次试验错过好区域的概率为 1 − q。B 次独立试验全部错过的概率相乘，再取补集。',
      '要求命中概率达到 c。取对数后除以负的对数未命中概率，不等号要反向。所需次数向上取整。',
    ],
  },
  xgboost: {
    en: [
      'G sums gradients and H sums curvatures in one leaf. With positive damped curvature, the best correction points against G. S measures its potential benefit.',
      'Score the two children separately, allowing each to choose its own correction. The half comes from the quadratic approximation.',
      'Subtract the parent’s score inside the brackets, then charge γ for the extra leaf. The resulting gain can be negative.',
    ],
    zh: [
      'G 汇总叶内梯度，H 汇总曲率。加正则后的曲率为正时，最佳修正与 G 方向相反。S 衡量可获收益。',
      '给左右子节点分别计分，允许各自选修正量。二分之一来自二次近似。',
      '括号内减去父节点分数，括号外再扣新增叶子的代价 γ。最后的增益可能为负。',
    ],
  },
  'why-should-i-trust-you': {
    en: [
      'Nearby variants receive larger weights. The explanation trades a close fit to the model in that neighborhood against its own complexity.',
      'For a linear explanation, switch one interpretable feature on while holding the others fixed. Its coefficient gives the local fitted change.',
    ],
    zh: [
      '离待解释样本近的变体权重更大。解释模型要在邻域内贴近原模型，同时控制自身复杂度。',
      '对线性解释，保持其他特征不变，打开一个可解释特征。对应系数就是局部拟合值的变化。',
    ],
  },
  'unified-approach-interpreting-model-predictions': {
    en: [
      'Start with a subset S of features fixed at this example’s values. Average the model output over the remaining uncertainty under the conditional distribution.',
      'Imagine revealing features in random order. The factorial weight is the chance that exactly the features in S precede i.',
      'For each order, compare the output estimate just after revealing i with the one just before. Average these increments using the preceding weights.',
      'The contributions reconstruct the full prediction when added to the empty-set baseline. Different definitions of missing features can change that allocation.',
    ],
    zh: [
      '把特征子集 S 固定为这个样本的取值，再按条件分布对剩余不确定性下的模型输出求平均。',
      '想象按随机顺序揭开特征。阶乘组成的权重是恰好由 S 中的特征排在 i 之前的概率。',
      '对每种顺序，比较揭开 i 前后的输出估计。按上一行的权重对这些增量求平均。',
      '把各项贡献加到空集基准上，可以还原完整预测。改变缺失特征的定义，贡献分配也可能改变。',
    ],
  },
  'calibration-modern-neural-networks': {
    en: [
      'Within each nonempty confidence bin, take the absolute gap between accuracy and mean confidence. Weight it by the fraction of predictions in that bin.',
      'Divide all logits by the same positive temperature before normalization. This changes probabilities while preserving the order of classes.',
      'Choose the temperature on validation data by minimizing the negative log probability of correct labels. Evaluate calibration on separate data.',
    ],
    zh: [
      '在每个非空置信度分箱内，取准确率与平均置信度之差的绝对值，再按落入该箱的预测占比加权。',
      '归一化前把所有 logit 除以同一正温度。概率会变，类别顺序保持不变。',
      '在验证集上最小化正确标签的负对数概率，选定温度。另用独立数据评估校准情况。',
    ],
  },
  'causal-diagrams-empirical-research': {
    en: [
      'The observed completion rate averages over the mix of difficulties among people who actually received action x.',
      'For the intervention, apply each action to the same target population mix. This substitution needs the stated adjustment assumptions and overlap.',
      'The arrows show why Z matters. Difficulty can influence both the reminder and completion, opening a second path between X and Y.',
    ],
    zh: [
      '观测完成率按实际接受操作 x 的人群中的难度构成求平均。',
      '考察干预时，每种操作都使用同一目标人群的难度构成。这样替换权重需要满足前述调整条件和重叠性。',
      '箭头说明 Z 为什么重要。难度可以同时影响提醒和完成情况，在 X 与 Y 之间形成另一条路径。',
    ],
  },
} satisfies EquationNotes;
