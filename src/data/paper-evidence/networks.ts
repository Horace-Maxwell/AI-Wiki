import type { EvidenceCheck } from './types';
export default {
  'neural-networks-physical-systems-emergent': {
    claim: {
      en: 'An asynchronous update can lower energy and still end at a spurious memory.',
      zh: '异步更新可以降低能量，却最终落在伪记忆上。',
    },
    overreach: {
      en: 'Energy descent guarantees retrieval of the intended stored pattern.',
      zh: '能量下降保证找回想要的存储模式。',
    },
    why: {
      en: 'A local minimum can pass every single-bit test. Compare the final bits with the stored patterns. Stability and correct retrieval answer different questions.',
      zh: '局部极小点可能通过每一次单比特翻转检查。再把最终位串和已存模式逐一比对。稳定性和正确回忆问的是两件事。',
    },
  },
  'learning-representations-back-propagating-errors': {
    claim: {
      en: 'Two downstream uses can both contribute to the gradient of a shared value.',
      zh: '同一个值在下游被用了两次，两条支路都能对它的梯度作贡献。',
    },
    overreach: {
      en: 'The larger downstream derivative is the only one sent back through a shared value.',
      zh: '共享值只会收到下游较大的那个导数。',
    },
    why: {
      en: 'Perturb the shared value once. Both uses change at the same time. Their signed effects add and can even cancel. A large individual contribution can therefore leave a small total.',
      zh: '扰动一次共享值，两处使用都会同时变化。带符号的影响相加，甚至可能抵消。所以单条支路的贡献很大，总和也可能很小。',
    },
  },
  'approximation-superpositions-sigmoidal-function': {
    claim: {
      en: 'The approximation theorem guarantees existence for the stated class of functions.',
      zh: '对定理规定的函数类别，近似定理保证这样的网络存在。',
    },
    overreach: {
      en: 'The theorem supplies a training procedure that finds the approximating network.',
      zh: '定理给出了能找到这个近似网络的训练程序。',
    },
    why: {
      en: 'Look at what the proof has to produce. Showing that some weights attain a target accuracy leaves the search time, network width and optimizer unspecified.',
      zh: '看看证明需要交付什么。证明存在达到目标精度的权重后，寻找权重的时间、所需宽度和优化器仍可未知。',
    },
  },
  'long-short-term-memory': {
    claim: {
      en: 'A unit self-connection preserves a derivative along one direct path.',
      zh: '系数为一的自连接能沿一条直接通路保留导数。',
    },
    overreach: {
      en: 'A unit self-connection keeps every gate gradient at one.',
      zh: '系数为一的自连接让每个门的梯度都等于一。',
    },
    why: {
      en: 'Trace the path through the cell, then through a saturated gate. The gate contributes its own derivative. Its slope can be tiny while the direct path retains unit gain.',
      zh: '先沿细胞内部走，再穿过一个饱和的门。门还会乘上自己的导数。直接通路的增益仍为一时，门的斜率却可能很小。',
    },
  },
  'gradient-based-learning-applied-document': {
    claim: {
      en: 'A shifted image can shift a convolutional response map.',
      zh: '平移图像可以让卷积响应图跟着平移。',
    },
    overreach: {
      en: 'Weight sharing alone makes the final class unchanged under translation.',
      zh: '只靠权重共享，就能让最终类别对平移保持不变。',
    },
    why: {
      en: 'Slide a stroke one pixel with unit stride, away from the edge. A detector lights up at a new location. The next operation determines whether that location affects the class.',
      zh: '在远离边界、步幅为一时，把笔画移一个像素。检测器会在新位置亮起。下一步怎么处理位置，决定它会不会影响类别。',
    },
  },
  'reducing-dimensionality-data-neural-networks': {
    claim: {
      en: 'Low reconstruction error means the decoder reproduced the input well under the chosen loss.',
      zh: '重建误差低，说明按选定损失衡量，解码器较好地还原了输入。',
    },
    overreach: {
      en: 'The code with the lowest reconstruction error is the best code for classification.',
      zh: '重建误差最低的编码也最适合分类。',
    },
    why: {
      en: 'Imagine a tiny mark that determines the class against a complicated background. Preserving the background can dominate pixel loss while the code discards the mark. Test the labels directly.',
      zh: '设想复杂背景上有个决定类别的小标记。保住背景就能大幅降低像素损失，编码却可能丢掉标记。分类还得直接用标签来测。',
    },
  },
  'understanding-difficulty-training-deep-feedforward': {
    claim: {
      en: 'Balancing input and output widths can stabilize average signal variance at initialization.',
      zh: '初始化时兼顾输入和输出宽度，有助于稳定信号的平均方差。',
    },
    overreach: {
      en: 'The variance calculation ensures every direction keeps its length throughout training.',
      zh: '方差计算保证在整个训练过程中，每个方向的长度都不变。',
    },
    why: {
      en: 'Average squared length can stay fixed when one direction stretches and another shrinks. Training also changes the independence assumptions used in the calculation.',
      zh: '一个方向拉长，另一个方向缩短，长度平方的平均值仍可能不变。训练还会改变计算时用到的独立性条件。',
    },
  },
  'imagenet-classification-deep-convolutional-neural': {
    claim: {
      en: 'Top-five error counts whether the true label falls outside five guesses.',
      zh: '前五错误率统计的是正确标签有没有落在五个猜测之外。',
    },
    overreach: {
      en: 'Top-five error measures how accurately the network reports its confidence.',
      zh: '前五错误率衡量网络报告的置信度有多准。',
    },
    why: {
      en: 'Multiply every logit by the same positive number. The order stays fixed while the softmax probabilities change. A ranking score cannot distinguish those probabilities.',
      zh: '给每个分数乘同一个正数。排序不变，softmax 概率却会变化。只看排名的指标分辨不出这些概率。',
    },
  },
  'difficulty-training-recurrent-neural-networks': {
    claim: {
      en: 'Norm clipping can bound the size of a large raw gradient.',
      zh: '按范数裁剪能限制过大的原始梯度。',
    },
    overreach: {
      en: 'Norm clipping also restores a gradient lost across a long delay.',
      zh: '按范数裁剪还能恢复经过长时间间隔而消失的梯度。',
    },
    why: {
      en: 'Pick a norm below the cutoff. The multiplier is one, so the small gradient passes through unchanged. Recovering a long-range signal needs a separate mechanism.',
      zh: '取一个低于阈值的范数。乘数是一，微小的梯度原样通过。要恢复长距离信号，还需要其他机制。',
    },
  },
  dropout: {
    claim: {
      en: 'A scaled dropout unit can match its unmasked mean before a nonlinearity.',
      zh: '经过缩放的随机失活单元，可以在非线性变换前保持原来的均值。',
    },
    overreach: {
      en: 'Matching that mean guarantees identical outputs after a nonlinear layer.',
      zh: '均值相同就能保证经过非线性层后输出也相同。',
    },
    why: {
      en: 'Square a random activation and average the squares. The result includes its variance. Squaring the mean loses that term. Moving an average through a nonlinear function can change the result.',
      zh: '先把随机激活值平方再求平均，结果中含有方差。把均值平方会少掉这一项。非线性函数和取平均交换顺序，答案可能变。',
    },
  },
  'adam-method-stochastic-optimization': {
    claim: {
      en: 'Bias correction compensates for moments initialized at zero.',
      zh: '偏差修正补偿了矩估计从零开始带来的偏差。',
    },
    overreach: {
      en: 'The first-step correction proves that Adam converges for every convex sequence.',
      zh: '首步偏差修正证明 Adam 对所有凸损失序列都收敛。',
    },
    why: {
      en: 'The first update examines two moving averages at one instant. A convergence claim concerns the entire sequence. Later counterexamples exploit how quickly the optimizer forgets large gradients.',
      zh: '首步只检查了某一时刻的两个移动平均。收敛性谈的是整个序列。后来的反例利用了优化器迅速淡忘大梯度的特点。',
    },
  },
  'batch-normalization': {
    claim: {
      en: 'A training example’s normalized value can depend on its batch companions.',
      zh: '一个训练样本的归一化结果会受同批其他样本影响。',
    },
    overreach: {
      en: 'Faster training identifies the sole mechanism responsible for the speedup.',
      zh: '训练变快就能找出提速的唯一机制。',
    },
    why: {
      en: 'The batch changes the mean and variance. The training recipe may change the allowed step size as well. A time to target measures the combined outcome. Isolate the proposed mechanism with controlled variants.',
      zh: '批次改变均值和方差，训练方案还可能改变可用步长。达到目标的时间记录的是综合结果。要区分机制，需要控制变量。',
    },
  },
  'delving-deep-rectifiers': {
    claim: {
      en: 'The negative slope enters the initialization scale under the symmetry assumption.',
      zh: '在对称性假设下，负半轴斜率会进入初始化尺度的计算。',
    },
    overreach: {
      en: 'The initialization rule guarantees symmetry after the slope is learned.',
      zh: '初始化规则保证学完斜率后激活仍保持对称。',
    },
    why: {
      en: 'The calculation splits positive and negative inputs evenly at the start. Count them again after learning. Both their proportions and the slope can have changed.',
      zh: '计算从正负输入各占一半出发。学完后再数一遍。两边的比例和负半轴斜率都可能变了。',
    },
  },
  'deep-residual-learning-image-recognition': {
    claim: {
      en: 'A shortcut adds an identity term to the local Jacobian of the sum.',
      zh: '捷径给加法节点的局部雅可比矩阵添了一项单位阵。',
    },
    overreach: {
      en: 'Adding more residual layers guarantees a lower test error.',
      zh: '增加残差层数保证测试错误率下降。',
    },
    why: {
      en: 'The identity term changes how gradients travel. Compare the deepest CIFAR model with the shallower one in the same study. Fitting the training set very well still left a larger test error.',
      zh: '单位阵改变了梯度传递方式。把论文中最深的 CIFAR 模型和较浅的模型对比。它把训练集拟合得很好，测试错误率却更高。',
    },
  },
  'layer-normalization': {
    claim: {
      en: 'Layer normalization can compute its statistics within one example.',
      zh: '层归一化能在单个样本内部计算统计量。',
    },
    overreach: {
      en: 'Removing batch dependence makes layer normalization the best choice for convolutional networks.',
      zh: '去掉批次依赖就让层归一化成为卷积网络的最佳选择。',
    },
    why: {
      en: 'The axis used for the mean is a design choice. The paper’s convolutional comparisons and recurrent comparisons give different evidence. Match the architecture before transferring the conclusion.',
      zh: '沿哪个轴求平均是设计选择。文中的卷积网络对照和循环网络对照给出的证据不同。迁移结论前先匹配架构。',
    },
  },
  'distilling-knowledge-neural-network': {
    claim: {
      en: 'A teacher’s soft targets can convey relationships among alternative labels.',
      zh: '教师给出的软目标能传递候选标签之间的关系。',
    },
    overreach: {
      en: 'The student’s training set accounts for all data used to produce those targets.',
      zh: '学生的训练集涵盖了生成这些目标所用的全部数据。',
    },
    why: {
      en: 'Trace one soft target back to its source. The teacher learned its distribution in an earlier training run. A budget for the whole system needs to count that run too.',
      zh: '沿一个软目标追到源头。教师在更早的训练中学到了这个分布。核算整套系统的预算时，那次训练也得算。',
    },
  },
  'lottery-ticket-hypothesis': {
    claim: {
      en: 'Retraining a selected subnetwork can depend on its starting weights.',
      zh: '重新训练选中的子网时，结果可能取决于初始权重。',
    },
    overreach: {
      en: 'The size of the final subnetwork measures the cost of discovering it.',
      zh: '最终子网的大小衡量了发现这个子网的成本。',
    },
    why: {
      en: 'Reconstruct the sequence of pruning rounds. Earlier rounds still trained networks containing many weights later removed. Include that work in a search budget.',
      zh: '把多轮剪枝的顺序写出来。早期训练时仍有大量后来才被删掉的权重。评估搜索预算时要把这部分工作算进去。',
    },
  },
  'reconciling-modern-machine-learning-practice': {
    claim: {
      en: 'Two fits can interpolate the same data and have different test errors.',
      zh: '两个模型都能插值同一批数据，测试误差却可以不同。',
    },
    overreach: {
      en: 'The test-error peak must occur when parameter count equals sample count.',
      zh: '测试误差的峰值必定出现在参数数目等于样本数时。',
    },
    why: {
      en: 'The relevant transition is where the model can first fit the data exactly. Architecture, regularization and the preferred solution can move that transition or smooth the peak.',
      zh: '关键转折在模型开始能够精确拟合数据的地方。架构、正则化和对解的偏好可以移动转折位置，或抹平峰值。',
    },
  },
  'model-agnostic-meta-learning-fast': {
    claim: {
      en: 'A learner can adapt with one update using data from several trajectories.',
      zh: '学习器可以用多条轨迹的数据做一次适应更新。',
    },
    overreach: {
      en: 'A single policy update means the learner observed a single trajectory.',
      zh: '策略只更新一次，就说明学习器只看了一条轨迹。',
    },
    why: {
      en: 'Count the samples used to estimate the gradient before counting optimization steps. Many rollouts can be averaged into one gradient and one parameter change.',
      zh: '先数估计梯度用了多少样本，再数优化步数。多次试跑可以平均成一个梯度，只改一次参数。',
    },
  },
  'overcoming-catastrophic-forgetting-neural-networks': {
    claim: {
      en: 'A diagonal importance penalty discourages movement in selected coordinates.',
      zh: '对角重要性惩罚会限制某些坐标上的移动。',
    },
    overreach: {
      en: 'The penalty captures every combination of changes that preserves an old task.',
      zh: '这项惩罚能刻画所有可保留旧任务表现的联合变化。',
    },
    why: {
      en: 'Move two weights together so that their effects offset. A diagonal sum charges for each move separately. It has no cross term to describe that compensation.',
      zh: '让两个权重一起变，刚好互相抵消。对角形式会给两次移动分别计费，没有交叉项来表示这种补偿。',
    },
  },
  'neural-ordinary-differential-equations': {
    claim: {
      en: 'Solver tolerance can change the amount of computation for the same network.',
      zh: '同一个网络换一个求解容差，计算量可能改变。',
    },
    overreach: {
      en: 'Two neural ODEs with the same number of parameters take the same time to solve.',
      zh: '两个神经常微分方程的参数数目相同，求解时间就相同。',
    },
    why: {
      en: 'A solver can evaluate the same learned vector field repeatedly to control numerical error. Count those evaluations. A more difficult trajectory can require many more of them.',
      zh: '为了控制数值误差，求解器可能反复计算同一个学到的向量场。数一数调用次数。更难处理的轨迹可能需要更多次。',
    },
  },
} satisfies Record<string, EvidenceCheck>;
