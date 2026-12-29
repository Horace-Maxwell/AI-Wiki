import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'lines-planes-closest-fit-systems': {
    a: 0,
    b: 1,
    prompt: {
      en: 'Keep a point exactly 3 units above a line at the same horizontal coordinate. Tilt the line. What happens to the shortest distance?',
      zh: '在同一横坐标处，点始终位于直线上方 3 个单位。把直线倾斜，最短距离怎么变？',
    },
    why: {
      en: 'The shortest path is perpendicular to the line. At slope 1 that path is diagonal, with length 3 divided by the square root of two. Only the vertical gap stays fixed.',
      zh: '最短路径与直线垂直。斜率为 1 时，垂线段变斜，长度是 3 除以根号二。固定的是竖直间距。',
    },
  },
  'nearest-neighbor-pattern-classification': {
    a: 0.25,
    b: 0.5,
    prompt: {
      en: 'In a large sample, copy the nearest neighbor’s label. What happens to the extra error over the best local rule as the two labels become equally likely?',
      zh: '在大样本下照抄最近邻的标签。两类变得同样常见时，相对局部最优规则多出的错误率会怎样变？',
    },
    why: {
      en: 'At a tie, even the best rule misses half the time. An independent neighbor misses half the time too. Their gap vanishes even as the neighbor’s own error increases.',
      zh: '两类平分时，最优规则也会错一半。独立抽到的邻居同样错一半。最近邻自身的错误率升高了，与最优规则的差距却消失了。',
    },
  },
  'maximum-likelihood-incomplete-data-em': {
    a: 0.2,
    b: 0.8,
    prompt: {
      en: 'Use the same observed counts in both runs. Raise the initial estimate. Where does the estimate land after one EM update?',
      zh: '两次都用同一组观测计数。提高初始估计，做一次 EM 更新后，估计值会怎么变？',
    },
    why: {
      en: 'A higher starting value assigns more of the 125 ambiguous cases to the hidden group. Adding that mass to both numerator and denominator pushes their ratio closer to one.',
      zh: '初值越高，125 个归属不明的样本中分给隐含组的份额就越大。分子分母同时加上这份计数，原本小于一的比值就更接近一。',
    },
  },
  'bootstrap-methods': {
    a: 10,
    b: 20,
    prompt: {
      en: 'Draw as many times as there are records, with replacement. Double the dataset. What happens to the expected number of distinct records drawn?',
      zh: '有多少条记录就有放回地抽多少次。数据集翻倍时，预计抽到的不同记录数会怎样变？',
    },
    why: {
      en: 'One record can appear several times. Count each record once if it appears at all. The two expected counts are about 6.51 and 12.83, each well below the number of draws.',
      zh: '一条记录可能反复出现。只要抽中过，就把该记录计一次。两次的期望约为 6.51 和 12.83，都明显小于抽取次数。',
    },
  },
  'theory-learnable': {
    a: 10,
    b: 100,
    prompt: {
      en: 'Keep the accuracy and confidence requirements fixed. With ten times as many candidate rules, what happens to the sufficient sample count in this bound?',
      zh: '固定精度和置信要求。候选规则增至十倍时，这个界给出的充分样本量怎样变？',
    },
    why: {
      en: 'The count enters a logarithm. Multiplying the number of rules by ten adds roughly 46 examples here. This is a sufficient bound, so a smaller dataset can still work.',
      zh: '候选数出现在对数里。规则数乘十，这里的样本量只增加约 46 个。这个界给的是充分条件，样本更少也可能学好。',
    },
  },
  'induction-decision-trees': {
    a: 2,
    b: 8,
    prompt: {
      en: 'A balanced dataset splits into two groups of ten. Swap which child gets most of the positives. Does the information gain change?',
      zh: '正负各半的数据分成两组，每组十条。把正例较多的一组换到另一边，信息增益会怎么变？',
    },
    why: {
      en: 'Each child still contains eight of one class and two of the other. Exchanging the names or sides of the classes leaves the weighted uncertainty unchanged.',
      zh: '每个子节点仍是一类八个、另一类两个。交换类别名称或左右位置，加权后的不确定性都一样。',
    },
  },
  'support-vector-networks': {
    a: -1,
    b: -2,
    prompt: {
      en: 'A negative example already sits on the correct margin. Push the score farther negative. What happens to this example’s hinge cost?',
      zh: '一个负例已经恰好落在正确一侧的间隔边界上。把得分再往负方向推，它的合页损失会怎样变？',
    },
    why: {
      en: 'The label reverses the sign of the score. Both margins are at least one, so the positive part of one minus the margin stays zero. This excludes regularization.',
      zh: '标签让分数变号。两次间隔都至少为一，一减间隔再取正部都得零。这里只计算该样本的损失，没加正则项。',
    },
  },
  'bagging-predictors': {
    a: 0,
    b: 0.5,
    prompt: {
      en: 'Average 25 predictors with unit error variance. How does the variance of that average change when the errors start moving together?',
      zh: '对 25 个预测器取平均，每个预测误差方差为一。误差开始同向变化时，平均误差的方差怎么变？',
    },
    why: {
      en: 'Uncorrelated errors leave variance 1/25. With correlation 0.5, half of the original variance behaves like a common error that averaging cannot cancel.',
      zh: '误差两两不相关时，平均后方差是 1/25。相关系数为 0.5 时，原方差的一半相当于共同误差，取平均也消不掉。',
    },
  },
  'decision-theoretic-generalization-line-learning': {
    a: 0.1,
    b: 0.5,
    prompt: {
      en: 'A weak learner loses its advantage over chance. How does the normalizing constant in this boosting round change?',
      zh: '弱学习器的表现退到随机猜测水平。本轮提升算法的归一化常数会怎样变？',
    },
    why: {
      en: 'At error 0.5 the learner gets zero vote weight. Both correct and incorrect samples keep their original weights. Their total is back to one.',
      zh: '错误率为 0.5 时，学习器的投票权重为零。分对和分错的样本都保留原权重，权重总和回到一。',
    },
  },
  'regression-shrinkage-selection-lasso': {
    a: -1,
    b: 1,
    prompt: {
      en: 'A least-squares coefficient crosses zero from one threshold to the other. With a penalty threshold of 1, how does the fitted coefficient change?',
      zh: '最小二乘系数从负阈值越过零点到达正阈值。惩罚阈值为 1，拟合系数怎么变？',
    },
    why: {
      en: 'Soft thresholding removes one unit of magnitude before restoring the sign. Both endpoint magnitudes are exactly one, leaving zero on both sides.',
      zh: '软阈值先把绝对值减掉一个单位，再恢复符号。两个端点的绝对值都恰好为一，收缩后都只剩零。',
    },
  },
  'density-based-algorithm-discovering-clusters': {
    a: 0.9,
    b: 1,
    prompt: {
      en: 'Two points sit exactly one unit from the center. Expand the closed neighborhood to that distance. What happens to its count minus the required three points?',
      zh: '两个点距中心恰好一个单位。把闭邻域扩大到这个距离，邻域点数减去要求的三个点后，差值怎样变？',
    },
    why: {
      en: 'Both boundary points enter at once. Counting the center brings the total to three. A margin of zero already meets the minimum.',
      zh: '两个边界点同时进入。算上中心，正好三个。差值等于零就已经达标。',
    },
  },
  'random-forests': {
    a: 5,
    b: 10,
    prompt: {
      en: 'Each of three nodes draws a fresh candidate set from 20 features. Offer more features at each node. What happens to the chance that a particular feature appears at least once?',
      zh: '三个节点分别从 20 个特征中独立抽取候选集。每次多抽一些，指定特征至少出现一次的概率怎样变？',
    },
    why: {
      en: 'With ten candidates the feature has a half chance of missing each draw. Missing all three has probability 1/8. Being offered still gives no guarantee of winning the split.',
      zh: '每次抽十个，该特征每次落选的概率是一半。连续三次落选的概率只有 1/8。进入候选集也未必会被用来分裂。',
    },
  },
  'greedy-function-approximation': {
    a: 0,
    b: -6,
    prompt: {
      en: 'A tree leaf contains residuals 4, 2 and one adjustable value. Make the last residual more negative. Where does the new prediction go?',
      zh: '树叶里有残差 4、2 和一个可调值。让最后一项更负，新预测怎样变？',
    },
    why: {
      en: 'The negative residual cancels the first two. The mean correction becomes zero, so the old prediction of 6 survives even with a nonzero learning rate.',
      zh: '负残差抵消了前两项。平均修正量变为零，即使学习率不为零，预测也停在原来的 6。',
    },
  },
  'latent-dirichlet-allocation': {
    a: 0.5,
    b: 0.9,
    prompt: {
      en: 'A word is six times as likely in finance as in sports. Sports stories become more common. How does the probability of finance after seeing the word change?',
      zh: '一个词在财经报道中出现的概率是体育报道中的六倍。体育报道日益常见，看到这个词后判为财经的概率怎样变？',
    },
    why: {
      en: 'At 90% sports, the prior odds favor sports nine to one. A sixfold likelihood ratio cannot reverse that lead. Finance ends up at 40%.',
      zh: '体育报道占 90% 时，先验赔率是体育对财经九比一。六倍的似然比还不够逆转，财经的后验概率只剩 40%。',
    },
  },
  'visualizing-data-using-t-sne': {
    a: 2,
    b: 4,
    prompt: {
      en: 'Place three points at 0, 1 and x. Move the last point farther away. What happens to the normalized weight from 0 to x?',
      zh: '三个点在 0、1 和 x。把末点移远，从 0 指向 x 的归一化权重怎么变？',
    },
    why: {
      en: 'The weight for the fixed pair stays at 0.5. Both links reaching the moving point weaken. After counting both directions, the share for this link falls from about 0.083 to 0.045.',
      zh: '固定点对的权重仍为 0.5，通往移动点的两条连接都变弱。计入两个方向后，这条连接的份额从约 0.083 降到 0.045。',
    },
  },
  'random-search-hyper-parameter-optimization': {
    a: 0.05,
    b: 0.1,
    prompt: {
      en: 'A good setting becomes twice as likely on each independent trial. How many trials are needed to reach a 95% chance of at least one hit?',
      zh: '每次独立试验抽到好参数的概率翻倍。要让至少命中一次的概率达到 95%，所需试验次数怎样变？',
    },
    why: {
      en: 'Track the chance of missing every time. Multiplying by 0.9 on each miss reaches the target faster than multiplying by 0.95. Round the trial count up.',
      zh: '看每次都没抽中的概率。每次乘 0.9 比乘 0.95 更快降到目标以下。最后把试验次数向上取整。',
    },
  },
  xgboost: {
    a: 11,
    b: 15,
    prompt: {
      en: 'Keep the gradients and leaf cost fixed. Increase the regularization penalty. What happens to the net gain from splitting?',
      zh: '固定梯度和叶子成本，增大正则化惩罚。分裂得到的净增益会怎样变？',
    },
    why: {
      en: 'The potential benefit is 16 divided by curvature plus penalty. At a penalty of 13 the benefit just pays for the extra leaf. Beyond that the split loses value.',
      zh: '潜在收益等于 16 除以曲率和惩罚之和。惩罚为 13 时，收益刚好够支付新增叶子的成本。再增大就入不敷出。',
    },
  },
  'why-should-i-trust-you': {
    a: 0,
    b: 1,
    prompt: {
      en: 'The visible region still scores 0.8. Give more weight to a low-scoring hidden example. What happens to the fitted coefficient for showing the region?',
      zh: '区域可见时得分仍是 0.8。提高一个低分遮挡样本的权重，表示区域可见的拟合系数怎样变？',
    },
    why: {
      en: 'The coefficient subtracts the weighted hidden score from the visible score. The hidden mean drops below 0.8. The sign flips even though the visible score never changed.',
      zh: '系数等于可见得分减去遮挡时的加权均值。后者降到 0.8 以下，可见得分原封不动，系数却变了号。',
    },
  },
  'unified-approach-interpreting-model-predictions': {
    a: 7,
    b: 11,
    prompt: {
      en: 'A and B keep their individual scores. Raise the score they earn together. What happens to the credit assigned to A?',
      zh: 'A 和 B 的单独得分保持不变。提高两者合作的得分，分给 A 的贡献怎样变？',
    },
    why: {
      en: 'A adds the same amount when it enters first. When it enters after B, it now adds four more. Averaging both orders gives A two extra units.',
      zh: 'A 先加入时贡献没变，接在 B 后加入时却多贡献四个单位。两种顺序取平均，A 因此多得两个单位。',
    },
  },
  'calibration-modern-neural-networks': {
    a: 0.2,
    b: 0.8,
    prompt: {
      en: 'Two groups keep calibration gaps of 15 and 5 points. Give the first group more of the population. What happens to the overall weighted gap?',
      zh: '两组的校准差距固定为 15 和 5 个百分点。让第一组占更大比例，总体加权差距会怎样变？',
    },
    why: {
      en: 'More observations now receive the larger gap. The population measure moves from 7 to 13 points without any change inside either group.',
      zh: '更多样本被计入差距较大的一组。两组内部都没变，总体指标却从 7 个百分点升到 13 个百分点。',
    },
  },
  'causal-diagrams-empirical-research': {
    a: 0.2,
    b: 0.6,
    prompt: {
      en: 'Keep completion rates within each difficulty level fixed. Assign more hard tasks to the reminder group. How does its unadjusted lead change?',
      zh: '各难度内的完成率都固定。给提醒组分配更多难题，未经调整的领先幅度会怎样变？',
    },
    why: {
      en: 'Completion in the reminder group falls from 82% to 66% as the mix changes. The comparison group stays at 72%. The reversal alone cannot tell us what a reminder causes.',
      zh: '题目构成变化让提醒组的完成率从 82% 降至 66%，对照组仍为 72%。光看这次逆转，推不出提醒的因果作用。',
    },
  },
} satisfies Record<string, PredictionPrompt>;
