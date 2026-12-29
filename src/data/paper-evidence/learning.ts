import type { EvidenceCheck } from './types';
export default {
  'lines-planes-closest-fit-systems': {
    claim: {
      en: 'An orthogonal fit minimizes the sum of squared perpendicular distances.',
      zh: '正交拟合使垂直于拟合线的距离平方和最小。',
    },
    overreach: {
      en: 'The same fitted line also minimizes vertical prediction errors.',
      zh: '这条拟合线同时使纵向预测误差最小。',
    },
    why: {
      en: 'Move a point straight down, then move it along the line’s normal. The two distances generally differ. The choice depends on what error the task asks us to pay for.',
      zh: '把一点竖直下移，再沿直线的法向移动。两段距离通常不同。选哪一种取决于任务要为哪种误差付代价。',
    },
  },
  'nearest-neighbor-pattern-classification': {
    claim: {
      en: 'Local label disagreement helps explain the limiting nearest-neighbor error.',
      zh: '局部标签不一致有助于解释最近邻的极限误差。',
    },
    overreach: {
      en: 'The limiting bound tells us how many training cases suffice for a new dataset.',
      zh: '极限界给出了新数据集需要多少训练样本。',
    },
    why: {
      en: 'Even a large finite sample may leave a query far from its closest neighbor. The limiting argument supplies no universal distance or sample-size threshold.',
      zh: '有限样本即使很多，查询点到最近邻也可能很远。极限论证没有给出通用的距离阈值或样本量门槛。',
    },
  },
  'maximum-likelihood-incomplete-data-em': {
    claim: {
      en: 'An exact EM step can keep the observed likelihood unchanged.',
      zh: '精确的 EM 步可能让观测似然保持不变。',
    },
    overreach: {
      en: 'A flat likelihood trace certifies the global maximum.',
      zh: '似然曲线变平就证明找到了全局最大值。',
    },
    why: {
      en: 'A point that no longer moves can be stationary. Restart from another split and compare the attained likelihoods. A higher one would immediately refute global optimality.',
      zh: '停住的位置可能只是驻点。换一种初始划分再跑，比较最终似然。只要找到更高的结果，就能排除原先的全局最优判断。',
    },
  },
  'bootstrap-methods': {
    claim: {
      en: 'More bootstrap draws can stabilize an estimate conditional on the sample.',
      zh: '增加自助重抽次数，可以让基于当前样本的估计更稳定。',
    },
    overreach: {
      en: 'More bootstrap draws uncover rare outcomes missing from the sample.',
      zh: '增加自助重抽次数，可以找出原样本中没出现的稀有结果。',
    },
    why: {
      en: 'Write down the distinct records available for resampling. Increasing the draw count changes their multiplicities. An absent record still has zero chance of being drawn.',
      zh: '列出能被重抽的不同记录。抽得更多会改变重复次数。原来就没有的记录仍然抽不到。',
    },
  },
  'theory-learnable': {
    claim: {
      en: 'A tighter error tolerance can increase the sufficient sample bound.',
      zh: '把容许误差收紧，充分样本量的界可能增大。',
    },
    overreach: {
      en: 'The same bound tells us how quickly we can find a consistent rule.',
      zh: '这个界还告诉我们找到一致规则需要多长时间。',
    },
    why: {
      en: 'The counting argument controls the risk of a bad candidate surviving the data. Locating a surviving rule can still take an expensive search.',
      zh: '计数论证控制的是差规则通过样本考验的风险。真正找出一个通过考验的规则，搜索成本仍可能很高。',
    },
  },
  'induction-decision-trees': {
    claim: {
      en: 'Information gain ranks candidate questions at the current node.',
      zh: '信息增益给当前节点的候选问题排序。',
    },
    overreach: {
      en: 'The question with greatest gain yields the smallest final tree.',
      zh: '选信息增益最大的问题会得到最小的整棵树。',
    },
    why: {
      en: 'The score looks one split ahead. Trace the remaining labels down each branch. Two apparently similar splits can leave very different subproblems.',
      zh: '这个分数只看到眼前一次划分。沿分支看看剩下的标签。眼前差不多的两次划分，可能留下难度迥异的子问题。',
    },
  },
  'support-vector-networks': {
    claim: {
      en: 'A kernel can evaluate a feature-space inner product without listing every coordinate.',
      zh: '核函数能在不逐个列出特征坐标的情况下求出内积。',
    },
    overreach: {
      en: 'Prediction time is independent of how many support vectors survive training.',
      zh: '预测时间与训练后留下多少支持向量无关。',
    },
    why: {
      en: 'Count the kernel terms in the decision function. Each retained support vector can add a comparison, even when the feature map itself remains implicit.',
      zh: '数一数判别函数里的核函数项。即便特征映射始终隐式表示，每个留下的支持向量仍可能多带来一次比较。',
    },
  },
  'bagging-predictors': {
    claim: {
      en: 'Shared errors can survive averaging many resampled predictors.',
      zh: '把许多重抽样预测器取平均，共有误差仍可能保留。',
    },
    overreach: {
      en: 'Doubling the number of predictors halves the variance of their mean.',
      zh: '预测器数量翻倍，平均预测的方差就减半。',
    },
    why: {
      en: 'The covariance term remains when the individual variance term shrinks. Give every tree the same error and watch what averaging does to it.',
      zh: '单项方差缩小时，协方差项还在。让每棵树犯完全相同的错，看看平均之后这个错会不会消失。',
    },
  },
  'decision-theoretic-generalization-line-learning': {
    claim: {
      en: 'A weak rule with weighted error one half gets zero voting weight.',
      zh: '加权错误率为一半的弱规则，其投票权重为零。',
    },
    overreach: {
      en: 'Every additional rule tightens the training bound by the same factor.',
      zh: '每增加一条规则，训练界都按同一比例收紧。',
    },
    why: {
      en: 'At an even split the log odds are zero and the normalizer is one. The next round’s progress depends on its error under the new weights.',
      zh: '对半分时，对数胜算为零，归一化因子为一。下一轮能前进多少，取决于新权重下的错误率。',
    },
  },
  'regression-shrinkage-selection-lasso': {
    claim: {
      en: 'Soft thresholding is exact in the stated orthogonal setting.',
      zh: '在给定的正交条件下，软阈值公式给出精确解。',
    },
    overreach: {
      en: 'Thresholding each marginal fit separately solves the correlated case too.',
      zh: '各自对单变量拟合结果取阈值，也能解出特征相关的情形。',
    },
    why: {
      en: 'If two columns overlap, changing one coefficient changes the residual seen by the other. Orthogonality is what removed that interaction in the example.',
      zh: '两列有重叠时，改变一个系数会改变另一列看到的残差。算例里的正交条件恰好消除了这种牵连。',
    },
  },
  'density-based-algorithm-discovering-clusters': {
    claim: {
      en: 'An efficient neighborhood index can speed up a density query.',
      zh: '高效的邻域索引能加快密度查询。',
    },
    overreach: {
      en: 'The reported runtime carries over to a radius covering nearly every point.',
      zh: '把半径扩大到几乎覆盖所有点，仍能沿用报告中的运行时间。',
    },
    why: {
      en: 'Even a perfect index must return the matching points. If nearly every point qualifies, just listing the neighbors for all queries can take quadratic work.',
      zh: '索引再好也得返回命中的点。如果几乎每个点都符合条件，光列出所有查询的邻居就可能需要平方级工作量。',
    },
  },
  'random-forests': {
    claim: {
      en: 'Sampling features can make tree errors less correlated.',
      zh: '抽取部分特征有机会降低树之间的错误相关性。',
    },
    overreach: {
      en: 'The forest with the least correlated trees has the lowest error.',
      zh: '树之间错误相关性最低的森林，错误率也最低。',
    },
    why: {
      en: 'Imagine trees that guess by independent coin flips. Agreement falls, yet their votes contain little information. Compare individual strength alongside correlation.',
      zh: '设想每棵树都独立抛硬币来猜。它们不常一致，投票却没多少信息。比较相关性时也要看单棵树有多强。',
    },
  },
  'greedy-function-approximation': {
    claim: {
      en: 'A smaller learning rate changes how many boosting rounds a good fit needs.',
      zh: '减小学习率会改变得到良好拟合所需的提升轮数。',
    },
    overreach: {
      en: 'The minimum on a repeatedly checked test curve is an unbiased final score.',
      zh: '反复查看测试曲线，再取最低点，就能得到无偏的最终分数。',
    },
    why: {
      en: 'Choosing a stopping round uses information from the curve. Reserve a separate validation curve for that choice and evaluate the selected model once on fresh cases.',
      zh: '选在哪一轮停下已经用到了曲线的信息。用单独的验证曲线做选择，再在新样本上评估选出的模型。',
    },
  },
  'latent-dirichlet-allocation': {
    claim: {
      en: 'An unlabeled evaluation document can influence the fitted topics.',
      zh: '没有标签的评测文档也能影响拟合出的主题。',
    },
    overreach: {
      en: 'Hiding class labels alone makes the topic evaluation strictly inductive.',
      zh: '只要藏起类别标签，主题评测就严格遵循归纳设置。',
    },
    why: {
      en: 'List the documents used to learn the representation. If the evaluation words were included, the model has already seen their distribution. Fit topics on training documents alone to test transfer to unseen text.',
      zh: '列出用来学习表示的文档。若其中含有评测文本，模型已经见过这些词的分布。只用训练文档学主题，才能考察迁移到新文本的效果。',
    },
  },
  'visualizing-data-using-t-sne': {
    claim: {
      en: 'The digit map can be checked against neighbors in the original space.',
      zh: '可以用原空间的近邻来核对数字样本的二维图。',
    },
    overreach: {
      en: 'Distances between islands in the map directly measure class separation.',
      zh: '图中各团之间的距离直接度量类别分离程度。',
    },
    why: {
      en: 'The objective puts high cost on losing nearby neighbors. Widely separated points can move a long way with little effect on that objective. Compare neighborhoods across several runs.',
      zh: '目标函数对丢失近邻的惩罚较大。远点即使移动很远，代价也可能变化很小。多跑几次，对照各点的近邻。',
    },
  },
  'random-search-hyper-parameter-optimization': {
    claim: {
      en: 'The success probability depends on how much search mass reaches a good region.',
      zh: '成功概率取决于搜索分布给好区域分了多少概率。',
    },
    overreach: {
      en: 'Two search procedures with equal trial counts consume equal compute.',
      zh: '两种搜索只要试验次数相同，计算开销就相同。',
    },
    why: {
      en: 'One trial might train a small model while another trains a much larger one. The probability calculation counts draws. For cost, sum actual training times or operations.',
      zh: '一次试验可能训练小模型，另一次却训练大得多的模型。概率计算数的是抽取次数。要算成本，得把实际训练时间或运算量加起来。',
    },
  },
  xgboost: {
    claim: {
      en: 'Regularization can turn a promising local split into a rejected split.',
      zh: '正则项能让原本有希望的局部划分被拒绝。',
    },
    overreach: {
      en: 'A positive local split score guarantees lower error on fresh examples.',
      zh: '局部划分得分为正，就保证新样本上的误差下降。',
    },
    why: {
      en: 'The score approximates a change on the current training examples, including the extra leaf cost. Fresh labels play no part in it. Check them separately.',
      zh: '分数近似计算当前训练样本上的变化，也计入了新增叶子的代价。新样本的标签没有参与计算，需要另行检验。',
    },
  },
  'why-should-i-trust-you': {
    claim: {
      en: 'A local explanation depends on how nearby examples are constructed.',
      zh: '局部解释取决于邻近样本的构造方式。',
    },
    overreach: {
      en: 'The highlighted region is the physical cause of the object’s class.',
      zh: '高亮区域是物体所属类别的物理成因。',
    },
    why: {
      en: 'Covering a patch changes the image the classifier receives. A model might respond to the covering artifact itself. Check realistic edits and the local fit before relying on the highlight.',
      zh: '遮住一块会改变分类器收到的图像。模型甚至可能对遮挡痕迹本身有反应。先看真实的编辑结果和局部拟合效果，再判断高亮是否可信。',
    },
  },
  'unified-approach-interpreting-model-predictions': {
    claim: {
      en: 'The two feature credits add up to the gain in this game.',
      zh: '在这个博弈中，两项特征贡献相加等于总增益。',
    },
    overreach: {
      en: 'A large credit predicts the effect of intervening on that feature.',
      zh: '贡献越大，干预这个特征造成的效果就越大。',
    },
    why: {
      en: 'The calculation averages changes across coalitions under a chosen background. A proxy may receive credit even if changing it would leave the underlying cause untouched.',
      zh: '计算在选定背景下，对加入不同特征组合带来的变化取平均。替代指标也能分到贡献，即使改动它根本不会改变背后的原因。',
    },
  },
  'calibration-modern-neural-networks': {
    claim: {
      en: 'Positive temperature scaling preserves the winning class of a logit vector.',
      zh: '用正温度缩放一组分数，会保留得分最高的类别。',
    },
    overreach: {
      en: 'Lower aggregate calibration error implies every subgroup is well calibrated.',
      zh: '总体校准误差降低，说明每个子群都已校准良好。',
    },
    why: {
      en: 'A bin can mix a group whose confidence is too high with another whose confidence is too low. The average may look accurate while each group is wrong.',
      zh: '同一个箱子里，可能一组过于自信，另一组信心不足。平均起来看着很准，分开看两组却都有偏差。',
    },
  },
  'causal-diagrams-empirical-research': {
    claim: {
      en: 'Adjustment depends on the assumed paths linking reminders and completion.',
      zh: '是否应当调整，取决于假设中提醒和完成之间有哪些路径。',
    },
    overreach: {
      en: 'Conditioning on more observed variables brings the estimate closer to the causal effect.',
      zh: '控制的观测变量越多，估计就越接近因果效应。',
    },
    why: {
      en: 'Mark a common effect of two causes. Conditioning on it can open a path between them. Check the direction of the arrows before choosing an adjustment set.',
      zh: '找出两个原因的共同结果。以它为条件反而可能打开两者之间的路径。选择调整变量前，先看箭头朝哪边。',
    },
  },
} satisfies Record<string, EvidenceCheck>;
