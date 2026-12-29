import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'neural-networks-physical-systems-emergent': {
    a: 1.5,
    b: 2,
    prompt: {
      en: 'A unit starts in the off state. Its neighbors supply 1.5 and a tie leaves the unit alone. Raise the threshold. How does the change in energy compare?',
      zh: '一个单元起初关闭，邻居合计输入 1.5，平局时保持原状。提高阈值后，能量变化量会怎么变？',
    },
    why: {
      en: 'At equality the update does nothing. The higher threshold also leaves the bit off. Without a flip, the energy change in both runs is zero.',
      zh: '相等时不更新。阈值提高后，单元依旧关闭。两次都没翻转，能量变化量都是零。',
    },
  },
  'learning-representations-back-propagating-errors': {
    a: -1,
    b: 0,
    prompt: {
      en: 'A shared value u = 2w feeds a square and a second branch worth 3u. Move w toward zero. How does the slope of their sum change?',
      zh: '共享值 u = 2w 分成两路，一路平方，另一路算 3u。让 w 往零靠，两路之和对 w 的导数怎么变？',
    },
    why: {
      en: 'At the fork the slopes add to 2u + 3. Multiply by the upstream slope of 2. The square’s contribution stops overpowering the other branch and the gradient changes sign.',
      zh: '分叉处先把导数加成 2u + 3，再乘上游导数 2。平方项的贡献不再压过另一条支路，梯度就变号了。',
    },
  },
  'approximation-superpositions-sigmoidal-function': {
    a: 0.75,
    b: 0.5,
    prompt: {
      en: 'A smooth sigmoid tries to mimic a step. Move toward the boundary on the side where the target is 1. What happens to the error?',
      zh: '用平滑的 S 形曲线逼近阶跃。从目标值为 1 的一侧走向分界点，误差怎么变？',
    },
    why: {
      en: 'At the boundary the sigmoid’s input is zero. Its output is exactly half, no matter how steep the slope. Farther to the right the output is closer to the target.',
      zh: '在分界点，S 形函数的输入为零，斜率再陡，输出也恰好是一半。往右走远些，输出才更接近目标。',
    },
  },
  'long-short-term-memory': {
    a: 0.99,
    b: 1,
    prompt: {
      en: 'A training signal travels through 100 identical links. Change the multiplier by one hundredth. How much of the signal reaches the start?',
      zh: '学习信号穿过 100 条相同的连接。每步乘数只改百分之一，传回起点的信号量会怎样变？',
    },
    why: {
      en: 'Multiplying by 0.99 repeatedly leaves about 37% of the starting signal. A unit multiplier keeps all of it on this direct path. Other paths in a full network can still change the total.',
      zh: '反复乘 0.99，最后约剩初始信号的 37%。换成一，这条直连路径就能全部保留。完整网络的其他路径仍能改变总梯度。',
    },
  },
  'gradient-based-learning-applied-document': {
    a: 5,
    b: 6,
    prompt: {
      en: 'Six shared filters are each five pixels wide and tall. Add one row and column to a square input. How often are the same coefficients used?',
      zh: '六个共享卷积核各有五行五列。方形输入多一行一列，相同系数被使用的次数会怎样变？',
    },
    why: {
      en: 'With no padding and stride one, each filter now fits at four positions instead of one. All 156 parameters, including biases, get used four times each.',
      zh: '不填充、步长为一时，每个卷积核从只有一个位置可放变成有四个位置。包括偏置在内，156 个参数都各用了四次。',
    },
  },
  'reducing-dimensionality-data-neural-networks': {
    a: -1,
    b: 1,
    prompt: {
      en: 'Flatten points on a parabola to the horizontal axis. Mirror a point across the vertical axis. What happens to the squared reconstruction error?',
      zh: '把抛物线上的点压到横轴上。将一个点沿纵轴左右镜像，重建误差的平方会怎么变？',
    },
    why: {
      en: 'The lost height is the square of the code. A sign flip leaves that height unchanged, and squaring the height again gives the same penalty.',
      zh: '丢掉的高度是编码的平方。编码变号，高度不变。再将高度平方，惩罚也相同。',
    },
  },
  'understanding-difficulty-training-deep-feedforward': {
    a: 100,
    b: 300,
    prompt: {
      en: 'Keep 100 inputs and use the same rule for initializing a nearly linear layer. Widen the output. How does the forward variance multiplier change?',
      zh: '近似线性层固定 100 个输入，初始化规则不变。增加输出宽度，前向方差的倍数怎样变？',
    },
    why: {
      en: 'The denominator adds input and output widths. It doubles from 200 to 400. With the same number of incoming terms, the forward multiplier falls by half.',
      zh: '分母是输入宽度加输出宽度，从 200 翻倍到 400。传入的项数没变，前向方差倍数就减半。',
    },
  },
  'imagenet-classification-deep-convolutional-neural': {
    a: 4,
    b: 5,
    prompt: {
      en: 'One more label gets a strictly higher score than the correct one. Does the top-five error indicator change?',
      zh: '又有一个标签的分数严格超过了正确标签。前五名错误指示值会怎么变？',
    },
    why: {
      en: 'Four competitors put the answer in fifth place, which counts as a hit. With five ahead, it lands in sixth. The score gap can be tiny and the evaluation still flips.',
      zh: '前面有四个竞争者，正确答案排第五，仍算命中。前面有五个就排到第六。分差再小，判分也会翻转。',
    },
  },
  'difficulty-training-recurrent-neural-networks': {
    a: 0.5,
    b: 2,
    prompt: {
      en: 'Scale up a gradient whose length is already above the clipping limit of 2. How does its length after clipping change?',
      zh: '一个梯度的长度已经超过裁剪上限 2。再放大它，裁剪后的长度怎样变？',
    },
    why: {
      en: 'Both raw vectors exceed the cap. The longer one is multiplied by a smaller factor, so each lands on the same circle of radius 2.',
      zh: '两个原始向量都超出上限。较长的向量乘以更小的缩放系数，最后都落在半径为 2 的同一个圆上。',
    },
  },
  dropout: {
    a: 0.25,
    b: 0.75,
    prompt: {
      en: 'An activation either stays at 8 or drops to zero. Reverse the odds of keeping it. How does its variance change?',
      zh: '激活值要么保持 8，要么变为零。把保留与丢弃的概率对调，方差怎样变？',
    },
    why: {
      en: 'The mean shifts, but the product of the keep and drop probabilities stays fixed. Multiplying that product by 64 gives the same variance for both settings.',
      zh: '均值变了，保留概率与丢弃概率的乘积却不变。用这个乘积乘 64，两种设定的方差相等。',
    },
  },
  'adam-method-stochastic-optimization': {
    a: 0.5,
    b: -0.5,
    prompt: {
      en: 'Start Adam at weight 1 with empty averages. Flip the gradient’s sign. Where does the weight land after one step?',
      zh: 'Adam 从权重 1 开始，两个滑动平均都从零起步。把梯度变号，迈出一步后的权重怎样变？',
    },
    why: {
      en: 'The squared gradient stays fixed. The bias-corrected first moment changes sign, so the update goes from subtracting about 0.03 to adding about 0.03.',
      zh: '梯度平方保持不变。偏差校正后的一阶矩变号，更新就从减去约 0.03 变成加上约 0.03。',
    },
  },
  'batch-normalization': {
    a: 3,
    b: 6,
    prompt: {
      en: 'The first two samples in a batch stay at 1 and 2. Increase the third. What happens to the normalized output for the unchanged middle sample?',
      zh: '批次的前两个样本固定为 1 和 2。只增大第三个，没动过的第二个样本经归一化后会怎么变？',
    },
    why: {
      en: 'At first the middle sample equals the batch mean. The mean then climbs to 3, putting the same sample below it. The positive denominator preserves the negative sign.',
      zh: '起初第二个样本正好等于批均值。均值随后升到 3，同一个样本就落到了均值以下。分母为正，输出因此为负。',
    },
  },
  'delving-deep-rectifiers': {
    a: 0,
    b: 1,
    prompt: {
      en: 'Initialize 128 incoming weights. Let more signal through the negative half of the activation. Which way should the initial weight spread move?',
      zh: '初始化 128 个传入权重。让激活函数的负半轴放过更多信号，初始权重的标准差应怎样变？',
    },
    why: {
      en: 'At slope zero only half the second moment survives under symmetry. At slope one both halves pass through. Halving the weight variance compensates, so its square root shrinks.',
      zh: '在对称假设下，斜率为零时二阶矩只保留一半，斜率为一时两边都能通过。权重方差减半才能抵消，取平方根得到的标准差也随之减小。',
    },
  },
  'deep-residual-learning-image-recognition': {
    a: -2,
    b: 0,
    prompt: {
      en: 'A shortcut carries 2. Turn a negative residual branch off. What happens to the sum before activation?',
      zh: '捷径传来 2。关掉输出为负的残差支路，激活前的和会怎样变？',
    },
    why: {
      en: 'The branch first cancels the shortcut. Once its contribution is zero the shortcut is still there, so the sum returns to 2.',
      zh: '起初残差恰好抵消捷径。残差支路归零时，捷径仍在传值，所以相加的结果回到 2。',
    },
  },
  'layer-normalization': {
    a: -1,
    b: 2,
    prompt: {
      en: 'Normalize the row (1, 3, x) across features. Change only x. Which way does the first normalized feature move?',
      zh: '对一行特征 (1, 3, x) 做层归一化。只改变 x，第一个特征的归一化结果会怎样变？',
    },
    why: {
      en: 'The first value equals the original row mean. Raising the third feature moves that mean above the first value. No other training example is involved.',
      zh: '第一个值起初等于行均值。提高第三个特征，行均值就超过了第一个值。整个变化只发生在一个样本里。',
    },
  },
  'distilling-knowledge-neural-network': {
    a: 1,
    b: 4,
    prompt: {
      en: 'A teacher gives logits 4, 2 and 0. Turn up the temperature. How does the probability of the middle option change?',
      zh: '教师模型给出三个分数 4、2 和 0。升高温度，中间选项的概率会怎样变？',
    },
    why: {
      en: 'The top score loses some of its lead as the gaps shrink. The middle option gets closer to its equal-share limit of one third.',
      zh: '分数差距缩小，最高分原有的优势减弱。中间选项分到更多概率，逐渐接近均分时的三分之一。',
    },
  },
  'lottery-ticket-hypothesis': {
    a: 1,
    b: 2,
    prompt: {
      en: 'Remove 20% of the remaining connections per round. What happens to the total percentage removed after another round?',
      zh: '每轮删除剩余连接的 20%。再剪一轮，累计删除的比例会怎样变？',
    },
    why: {
      en: 'The second cut applies to the 80% still present. It removes another 16 percentage points, taking the total to 36%.',
      zh: '第二刀的基数是留下的 80%。这一刀再去掉 16 个百分点，累计剪去 36%。',
    },
  },
  'reconciling-modern-machine-learning-practice': {
    a: 1,
    b: 0.1,
    prompt: {
      en: 'Two label projections both equal 1. Make one direction harder to fit by shrinking its singular value. How does the exact fit’s norm change?',
      zh: '两个方向的标签投影都等于 1。缩小一个奇异值，让这个方向更难拟合。精确解的范数怎样变？',
    },
    why: {
      en: 'To recover a unit output through a gain of 0.1, the coefficient must reach 10. That one coordinate now dominates the length of the fitted vector.',
      zh: '增益只有 0.1 时，要还原单位输出，系数就得达到 10。向量的长度几乎由这一个坐标决定。',
    },
  },
  'model-agnostic-meta-learning-fast': {
    a: 1,
    b: 1.25,
    prompt: {
      en: 'Take one inner learning step from zero. Raise the rate past the point that lands at the support optimum. How does the meta-gradient compare?',
      zh: '从零出发做一次内层更新。把学习率从恰好到达支持集最优点的值再调高一些，元梯度会怎样变？',
    },
    why: {
      en: 'At rate 1 the new position forgets its starting point, so the derivative through the step vanishes. At 1.25 the position hits the query optimum, so the other factor vanishes. Both products are zero.',
      zh: '学习率为 1 时，新位置不再依赖起点，穿过更新步骤的导数为零。取 1.25 时恰好到达查询集最优点，是另一个因子为零。两个乘积都为零。',
    },
  },
  'overcoming-catastrophic-forgetting-neural-networks': {
    a: 0,
    b: 2,
    prompt: {
      en: 'The old task prefers 2 and the new task prefers 8. Protect the old task more strongly. Where does the shared parameter settle?',
      zh: '旧任务偏好 2，新任务偏好 8。加强对旧任务的保护，共用参数会落到哪里？',
    },
    why: {
      en: 'With no penalty the new task gets its preferred 8. Giving the old solution twice the weight moves the compromise to 4.',
      zh: '没有惩罚时，新任务独自决定结果，取 8。旧解的权重变为新解的两倍，折中值就移到 4。',
    },
  },
  'neural-ordinary-differential-equations': {
    a: 1,
    b: 2,
    prompt: {
      en: 'Approximate exponential decay up to time 1 using equal Euler steps. Double the step count. How does the absolute error change?',
      zh: '用等步长欧拉法近似指数衰减，积分到时刻 1。步数翻倍，绝对误差怎样变？',
    },
    why: {
      en: 'One large step takes the state straight to zero. Two half steps each retain half the current state, leaving 0.25. That is closer to the exact value near 0.368.',
      zh: '一个大步把状态直接送到零。两个半步每次都保留当时的一半，最终剩下 0.25。它更接近约为 0.368 的精确值。',
    },
  },
} satisfies Record<string, PredictionPrompt>;
