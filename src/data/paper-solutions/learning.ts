import type { StepSolution } from './types';
export default {
  'lines-planes-closest-fit-systems': {
    answer: {
      en: 'Drop a perpendicular from the point to the line. Projecting the vertical gap of three units onto the unit normal gives the shortest distance. As the line gets steeper, that projection gets smaller.',
      zh: '从点向直线作垂线。把竖直方向相差的三个单位投到单位法向量上，就得到最短距离。斜率的绝对值越大，这个投影越短。',
    },
    math: 'd=\\frac{3}{\\sqrt{1+m^2}}',
    to: 'model',
  },
  'nearest-neighbor-pattern-classification': {
    answer: {
      en: 'At the same location two independent labels can still differ. With local positive probability p, one can be positive and the other negative in either order. The resulting disagreement is largest at an even split.',
      zh: '同一位置上独立抽取的两个标签也可能不同。设局部正例概率为 p，一正一负有两种顺序。两类各占一半时，分歧概率最大。',
    },
    math: "\\Pr(Y\\ne Y')=2p(1-p)",
    to: 'model',
  },
  'maximum-likelihood-incomplete-data-em': {
    answer: {
      en: 'Give each possible group a fraction of the record equal to its conditional probability under the current parameters. Add those fractions to form expected counts, then refit. The next round can split the same observations differently.',
      zh: '用当前参数算出一条记录属于各组的条件概率，按这个比例拆分。分数相加得到期望计数，再重新拟合。下一轮里，同一批观测的分配可能改变。',
    },
    math: 'N_k=\\sum_i\\Pr(Z_i=k\\mid x_i,\\theta)',
    to: 'model',
  },
  'bootstrap-methods': {
    answer: {
      en: 'One draw misses a particular row with probability one minus one over n. Raise that to the number of draws, then sum the miss probabilities over rows. For large n, about 37% of the rows are absent on average.',
      zh: '抽一次，错过某一行的概率是一减去 n 的倒数。把它乘方到抽样次数，再对各行的缺席概率求和。n 很大时，平均约有 37% 的行没有出现。',
    },
    math: '\\mathbb E[U]=n(1-1/n)^n',
    to: 'model',
  },
  'theory-learnable': {
    answer: {
      en: 'In the finite, realizable case with independent, identically distributed draws, bound the chance that any bad rule fits every sample. Multiplying the rule count by ten adds a logarithmic term to the sufficient bound before rounding. Keep the error tolerance and failure probability fixed.',
      zh: '在候选规则有限、存在完全正确的规则且独立同分布抽样时，给“某条坏规则碰巧全对”的概率设上界。误差容限和失败概率不变，规则数变成十倍，取整前的充分样本量界只多出一个对数项。',
    },
    math: '\\Delta m=\\frac{\\ln 10}{\\varepsilon}',
    to: 'model',
  },
  'induction-decision-trees': {
    answer: {
      en: 'Information gain subtracts the children’s weighted entropy from the parent’s entropy. Reversing the names of the children leaves the weighted sum untouched. A binary class proportion and its complement also have identical entropy.',
      zh: '信息增益是父节点的熵减去子节点的加权熵。交换左右分支的名字，加权和原封不动。二分类的比例换成它的补数，熵也一样。',
    },
    math: 'H_2(p)=H_2(1-p)',
    to: 'model',
  },
  'support-vector-networks': {
    answer: {
      en: 'A positive signed score gets the class right. The hinge keeps charging until that score reaches one. For instance, a signed score of 0.4 still costs 0.6 before multiplying by the penalty weight.',
      zh: '带符号得分大于零就分对了。合页损失要到得分达到一才归零。例如得分 0.4，乘上惩罚权重之前仍要付出 0.6。',
    },
    math: '\\ell=\\max(0,1-yf(x))',
    to: 'model',
  },
  'bagging-predictors': {
    answer: {
      en: 'A shared bias persists. For m errors with common variance and equal pairwise correlation, the covariance terms survive too. With positive correlation, increasing the number of predictors leaves a floor in the variance of their mean.',
      zh: '共同偏差会保留。若 m 个误差方差相同、两两相关系数也相同，协方差项也会留下。当相关系数为正时，无论增加多少预测器，均值方差都有下限。',
    },
    math: '\\operatorname{Var}(\\bar e)=\\sigma^2\\!\\left(\\rho+\\frac{1-\\rho}{m}\\right)',
    to: 'model',
  },
  'decision-theoretic-generalization-line-learning': {
    answer: {
      en: 'For a binary weak classifier better than chance, its vote weight is positive. A mistake multiplies the example weight by a factor above one and a correct prediction multiplies it by a factor below one. Normalize before fitting the next classifier.',
      zh: '二分类弱分类器优于随机猜测时，它的投票权重为正。错例的权重乘上大于一的因子，对例则乘上小于一的因子。归一化后再训练下一个分类器。',
    },
    math: "w_i'\\propto w_i\\exp(-\\alpha y_i h(x_i))",
    to: 'model',
  },
  'regression-shrinkage-selection-lasso': {
    answer: {
      en: 'In the normalized one-coordinate problem, the absolute-value penalty has a corner at zero. If the unpenalized estimate z lies within the threshold, zero minimizes the objective. Beyond that band, subtract the threshold from the magnitude.',
      zh: '在已归一化的单坐标问题里，绝对值惩罚在零处有折角。无惩罚估计 z 落在阈值范围内时，零使目标最小。越出这个范围，就把绝对值减去阈值。',
    },
    math: '\\hat w=\\operatorname{sign}(z)\\max(0,\\lvert z\\rvert-\\lambda)',
    to: 'model',
  },
  'density-based-algorithm-discovering-clusters': {
    answer: {
      en: 'Count the point itself in its closed neighborhood. At radius one both tied neighbors enter together. The count reaches three, just enough for core status in this example. A strict inequality would change the boundary case.',
      zh: '闭邻域里算上点自己。半径到一时，两个等距邻居同时进入，计数达到三，恰好满足算例中的核心点条件。若用严格小于号，边界上的答案就不同。',
    },
    math: '\\#\\{j:d(i,j)\\le\\varepsilon\\}\\ge 3',
    to: 'model',
  },
  'random-forests': {
    answer: {
      en: 'Each node samples candidate features before choosing the best split. When the usual winner is missing, another feature can lead the split. The resulting trees may make less correlated mistakes, though each individual tree can also get weaker.',
      zh: '每个节点先抽取候选特征，再选最好的切分。平时总胜出的特征没入选时，另一个特征就有机会带头切分。不同树的错误可能没那么同步，单棵树也可能变弱。',
    },
    to: 'research',
  },
  'greedy-function-approximation': {
    answer: {
      en: 'Within a leaf, the constant that minimizes squared residual error is the mean residual. Multiply that correction by the learning rate. A mean residual of four with a quarter step adds one to the old prediction.',
      zh: '同一叶子里，最能降低残差平方和的常数是平均残差。再用学习率缩放这次修正。平均残差为四，按四分之一步长更新，旧预测就加一。',
    },
    math: '\\Delta F=\\eta\\,\\frac{\\sum_{i\\in L}(y_i-F_i)}{\\lvert L\\rvert}',
    to: 'model',
  },
  'latent-dirichlet-allocation': {
    answer: {
      en: 'Other words help estimate the document’s topic proportions. Multiply a topic’s share by the likelihood of the observed word under that topic, then normalize. A word can favor finance while the overall document still favors sport.',
      zh: '其他词帮助估计文档里的主题比例。把某个主题的占比乘以该主题下出现当前词的概率，再归一化。一个词可以更像财经用语，整篇文章仍然偏向体育。',
    },
    math: 'p(k\\mid w,\\theta,\\phi)\\propto\\theta_k\\phi_{kw}',
    to: 'model',
  },
  'visualizing-data-using-t-sne': {
    answer: {
      en: 'The weight for a fixed pair depends on their distance, but the normalization sums weights over all ordered pairs. Move the third point and that shared denominator changes. Two stationary dots can therefore acquire a new normalized affinity.',
      zh: '固定一对点的权重由它们的距离决定，归一化分母却要把全部有序点对的权重加起来。挪动第三个点就能改变这个分母，所以两个静止点的归一化相似度也会变。',
    },
    math: 'q_{ij}=\\frac{w_{ij}}{\\sum_{k\\ne l}w_{kl}},\\quad w_{ij}=\\frac1{1+\\lVert y_i-y_j\\rVert^2}',
    to: 'model',
  },
  'random-search-hyper-parameter-optimization': {
    answer: {
      en: 'With a fixed independent hit probability p per trial, the chance of missing every time is a product. Set it below the tolerated miss rate and round the required count up. Near-duplicate trials can break the independence assumption.',
      zh: '每次独立尝试，命中率固定为 p，全部落空的概率就能连乘。让它不超过能接受的落空率，再把次数向上取整。高度重复的试验可能破坏独立假设。',
    },
    math: '(1-p)^n\\le 0.05\\;\\Rightarrow\\; n\\ge\\frac{\\ln 0.05}{\\ln(1-p)},\\quad 0<p<1',
    to: 'model',
  },
  xgboost: {
    answer: {
      en: 'Subtract the cost of the extra leaf from the improvement. Here the gross improvement drops to one when the regularization coefficient reaches 13. At that point the net gain is zero, so there is no positive incentive to split.',
      zh: '把改善量减去多长一片叶子的成本。算例里，正则系数达到 13 时，毛收益降到一。此时净增益为零，分裂已无正收益。',
    },
    math: '\\frac{16}{3+\\lambda}-1\\le0\\quad(\\lambda\\ge13)',
    to: 'model',
  },
  'why-should-i-trust-you': {
    answer: {
      en: 'In the two-level example, subtract the weighted average score with the region hidden from the score with it visible. Giving a low hidden score more weight widens the gap. The explanation depends on the chosen neighborhood.',
      zh: '在这个只有显隐两种状态的例子里，用显示时的得分减去遮住时的加权平均得分。让遮住时的低分更有分量，差距就拉大了。解释会随选取的邻域改变。',
    },
    math: '\\beta=\\bar y_{\\rm visible}-\\bar y_{\\rm hidden}',
    to: 'model',
  },
  'unified-approach-interpreting-model-predictions': {
    answer: {
      en: 'Add A first and record the gain. Then add A after B and record the gain again. Average those two contributions. For this two-feature game, each receives half of the extra effect that needs both features.',
      zh: '先加 A，记下增量。再让 B 先上场，然后加 A，记下第二次增量。把两次贡献平均。在这个双特征博弈里，只有合作才产生的额外效果由两者平分。',
    },
    math: '\\phi_A=\\tfrac12[(v_A-v_\\varnothing)+(v_{AB}-v_B)]',
    to: 'model',
  },
  'calibration-modern-neural-networks': {
    answer: {
      en: 'Weight each confidence bin’s absolute gap by its fraction of examples. Moving more examples into the bin with the larger gap raises the overall figure even as both gaps stay fixed.',
      zh: '用每个置信度分箱的样本占比给该箱的绝对差距加权。让更多样本落入差距较大的箱子，哪怕两个差距本身都没动，总指标也会上升。',
    },
    math: '\\mathrm{ECE}=\\sum_b\\frac{n_b}{n}\\,\\lvert\\mathrm{acc}_b-\\mathrm{conf}_b\\rvert',
    to: 'model',
  },
  'causal-diagrams-empirical-research': {
    answer: {
      en: 'Suppose task difficulty makes a reminder more likely and completion less likely. Then the reminder group inherits more hard cases. Compare within difficulty levels and combine using common weights, assuming these levels suffice to block confounding.',
      zh: '假设任务越难，越容易收到提醒，也越难完成。收到提醒的一组就会摊上更多难题。若按难度分层足以阻断混杂，就在各层内比较，再用同一组权重汇总。',
    },
    to: 'research',
  },
} satisfies Record<string, StepSolution>;
