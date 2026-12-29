import type { EquationNotes } from './types';
export default {
  'neural-networks-physical-systems-emergent': {
    en: [
      'Subtract the threshold from the weighted neighbor signals. A positive result favors switching on. At a tie keep the current bit.',
      'With symmetric connections each interacting pair appears twice in the sum. The half corrects the double count, and the threshold term charges each active bit.',
      'For one bit at a time with no self-connection, its change has the same sign as its net input. The leading minus sign makes energy fall on a flip.',
    ],
    zh: [
      '邻居信号加权求和后减去阈值。正数倾向于打开，打平时保持原来的位。',
      '连接对称时，每对相互作用在求和中出现两次。乘二分之一消除重复，阈值项则计入各个活跃位。',
      '每次只更新一个没有自连接的位。翻转时，位的变化与净输入同号，前面的负号就让能量下降。',
    ],
  },
  'learning-representations-back-propagating-errors': {
    en: [
      'Work backward. Add downstream error signals weighted by their connections, then multiply by the local sigmoid slope. A weight’s derivative is that local error times the activation arriving through the weight.',
    ],
    zh: [
      '从后往前算。先把下游误差信号按连接权重相加，再乘本地 sigmoid 斜率。对一条权重求导，就是本地误差乘沿这条连接传入的激活值。',
    ],
  },
  'approximation-superpositions-sigmoidal-function': {
    en: [
      'Each unit sees a weighted projection shifted by a bias. Apply the fixed S-shaped function and combine m such responses with output weights.',
      'Choose the continuous target and tolerance first. Some finite network then works uniformly on the cube. Its size can depend on both choices.',
    ],
    zh: [
      '每个单元先看加权投影加偏置，再经过固定的 S 形函数。最后用输出权重把 m 个响应加起来。',
      '先选连续目标和误差容限。随后可以找到某个有限网络，在整个立方体上都满足要求。网络大小可以随这两项而变。',
    ],
  },
  'long-short-term-memory': {
    en: [
      'The input gate scales what is written into the old state. The output gate separately controls how much of the transformed state is read out.',
      'Hold the writes fixed. A unit change can cross the direct state connection unchanged. Other derivative paths still run through gates and nonlinearities.',
      'For comparison, a plain scalar recurrence multiplies by a at every tick. The product over T ticks can vanish or explode in magnitude.',
    ],
    zh: [
      '输入门缩放写入旧状态的新内容。输出门另行控制变换后的状态有多少能被读出。',
      '固定写入量，沿状态直连通路传递的单位变化保持不变。其他求导路径仍会经过门和非线性函数。',
      '作为对照，普通标量递推每拍都乘 a。经过 T 拍，乘积的绝对值可能趋于零或急剧增大。',
    ],
  },
  'gradient-based-learning-applied-document': {
    en: [
      'Slide one small weight grid over the input. The offset indices u and v pick pixels, while the channel index k selects the shared filter and bias.',
      'A five-pixel window can start at positions 1 through 28 on a row of 32 pixels when there is no padding and stride is one.',
      'Each of six filters owns 25 weights and one bias. Moving a filter creates more activations while reusing the same parameters.',
    ],
    zh: [
      '让一小块权重在输入上滑动。偏移 u、v 选像素，通道编号 k 选共享卷积核和偏置。',
      '一行 32 像素，窗口宽 5，无填充且步长为 1，起点可从第 1 个像素一直到第 28 个。',
      '六个卷积核各有 25 个权重和一个偏置。移动窗口增加激活值的数量，各处仍共用同一组参数。',
    ],
  },
  'reducing-dimensionality-data-neural-networks': {
    en: [
      'In one restricted Boltzmann machine the biases score the visible and hidden states separately. The interaction term links the two layers.',
      'Lower energy gives a pair of states more probability. To normalize, divide by the sum of these exponential weights over all possible pairs.',
      'After unfolding the stack, encode x into z and decode it back. Squared distance is one way to score the reconstruction error.',
    ],
    zh: [
      '在一个受限玻尔兹曼机中，两项偏置分别给可见状态、隐藏状态打分。交互项把两层联系起来。',
      '能量越低，这对状态的概率越高。要归一化，就除以所有可能状态对的指数权重总和。',
      '网络展开后，先把 x 编码成 z，再解码回来。可以用平方距离度量重建误差。',
    ],
  },
  'understanding-difficulty-training-deep-feedforward': {
    en: [
      'In a near-linear layer, n uncorrelated input contributions add their variances. With independent zero-mean weights of variance v, the forward factor is about nv.',
      'Backpropagation uses the transpose, so it sums over the m output coordinates. A different layer width changes the factor in this direction.',
      'Use the average of the two widths as the effective width. A uniform draw from −a to a has variance a²/3, which gives the stated endpoints.',
    ],
    zh: [
      '在近线性层中，n 项不相关的输入贡献可以相加方差。若权重独立、均值为零、方差为 v，前向因子约为 nv。',
      '反向传播使用转置矩阵，因此要对 m 个输出坐标求和。两端宽度不同，反向因子也随之变化。',
      '把两端宽度的平均数当作有效宽度。区间 −a 到 a 上均匀分布的方差为 a²/3，反解就得到这两个端点。',
    ],
  },
  'imagenet-classification-deep-convolutional-neural': {
    en: [
      'The first expression keeps positive convolution responses. At the output, exponentiate each class score and divide by the sum to obtain probabilities.',
      'Count classes strictly above the true label and add one. Under this definition a tie does not outrank the true label.',
      'A rank equal to k still counts as a hit. The error indicator switches on only beyond that rank.',
    ],
    zh: [
      '第一个式子保留卷积响应的正值。到输出端，每个类别得分取指数后除以总和，得到概率。',
      '数出严格高于真实类别得分的类别，再加一。按这里的定义，同分不会排到真实类别前面。',
      '排名恰好为 k 仍算命中。只有排到 k 名之外，错误指示量才变为 1。',
    ],
  },
  'difficulty-training-recurrent-neural-networks': {
    en: [
      'Each Jacobian maps a small state change to the next one. Apply the rightmost matrix first. Repeated stretching or contraction compounds over time.',
      'Keep short gradients, including zero, as they are. For a norm above τ, divide by the norm to keep direction and multiply by τ to cap length.',
    ],
    zh: [
      '每个雅可比矩阵把小的状态变化传到下一步。先用最右侧的矩阵。反复拉伸或收缩会随时间累积。',
      '短梯度原样保留，零向量也一样。只有范数超过 τ，才除以范数保留方向，再乘 τ 限制长度。',
    ],
  },
  dropout: {
    en: [
      'A random switch m keeps a fixed activation h with probability p. Otherwise its output is zero.',
      'The average is the keep probability times h. Randomness disappears when the switch is always open or always closed.',
      'Inverted dropout divides retained values by p while training. That restores the original mean whenever p is positive.',
    ],
    zh: [
      '随机开关 m 以概率 p 保留固定激活值 h，其余时候输出零。',
      '均值等于保留概率乘 h。如果开关始终打开或始终关闭，随机性就消失。',
      '反向缩放的 dropout 在训练时把保留下来的值除以 p。只要 p 大于零，就能恢复原均值。',
    ],
  },
  'adam-method-stochastic-optimization': {
    en: [
      'Correct the running first and second moments for their zero start. Divide the first by the square root of the second plus ε outside the root. The minus sign takes a descent step.',
    ],
    zh: [
      '先对从零初始化的一阶矩和二阶矩做偏差修正。二阶矩开方后再加 ε，用一阶矩除以这个和。前面的负号给出下降方向。',
    ],
  },
  'batch-normalization': {
    en: [
      'Take one feature across m examples. Compute the batch mean first, then average the squared deviations with divisor m.',
      'Center the feature and divide by its stabilized standard deviation. The small ε keeps a constant batch from producing division by zero.',
      'A learned multiplier and offset let the network choose the scale and center it needs after normalization.',
    ],
    zh: [
      '沿 m 个样本看同一个特征。先求批均值，再把偏差平方相加并除以 m。',
      '先减去均值，再除以加过稳定项的标准差。批内数值完全相同时，小量 ε 能防止除零。',
      '用可学习的乘数和偏移量，让网络在归一化后自行选择需要的尺度和中心。',
    ],
  },
  'delving-deep-rectifiers': {
    en: [
      'Positive inputs pass through unchanged. The parameter a controls the slope on the negative side, including the zero slope of ordinary ReLU.',
      'For a symmetric input the two halves contribute equally to the second moment. Scaling one side by a multiplies that side’s contribution by a².',
      'Choose weight variance to cancel that retention factor and the n incoming terms. The derivation uses second moments, so a nonzero output mean matters.',
    ],
    zh: [
      '正输入原样通过，参数 a 控制负半轴的斜率。普通 ReLU 对应斜率为零。',
      '输入分布对称时，两侧对二阶矩贡献相等。把一侧乘 a，它对二阶矩的贡献就乘 a²。',
      '选权重方差来抵消保留因子与 n 个输入项带来的倍数。这里推的是二阶矩，输出均值不为零时要与方差区分。',
    ],
  },
  'deep-residual-learning-image-recognition': {
    en: [
      'Add the input and residual before the rectifier. The identity branch supplies the I in the derivative, but the active-unit mask can still block a coordinate after addition.',
    ],
    zh: [
      '先把输入与残差相加，再做整流。恒等分支贡献导数中的 I，但相加后的激活掩码仍可能挡住某个坐标。',
    ],
  },
  'layer-normalization': {
    en: [
      'Compute the mean and variance across H features of the same example at this step. A different example has its own statistics.',
      'Use the shared row statistics to normalize each coordinate, then give that coordinate its own gain and offset. One changed feature can affect its neighbors.',
    ],
    zh: [
      '在这一步，沿同一样本的 H 个特征求均值和方差。另一个样本单独统计。',
      '每个坐标先用这一行共用的统计量归一化，再加上各自的增益和偏移。一个特征改变，其他特征也可能受影响。',
    ],
  },
  'distilling-knowledge-neural-network': {
    en: [
      'Raising a positive temperature shrinks differences between scaled logits. More probability then reaches classes below the winner.',
      'Cross-entropy weights the student’s log probabilities by the teacher’s probabilities. A class can influence training even when it never ranks first.',
      'Blend the ordinary label loss with a softened teacher loss. The T² factor compensates for the approximate gradient shrinkage at high temperature.',
    ],
    zh: [
      '提高正温度会缩小缩放后分数的差距，得分较低的类别也能分到更多概率。',
      '交叉熵用教师概率给学生的对数概率加权。一个类即使从不排第一，也能影响训练。',
      '普通标签损失与软化后的教师损失按比例混合。高温下梯度近似缩小，乘 T² 用来补偿这种变化。',
    ],
  },
  'lottery-ticket-hypothesis': {
    en: [
      'The two networks share a mask. The ticket restores its original surviving weights, while the control initializes the same surviving connections afresh.',
      'Remove a fraction p of the weights still present at each round. The retained count follows a geometric sequence before integer rounding.',
      'Divide survivors by the original count and take the complement. Removing a fixed fraction of survivors gives smaller absolute cuts each round.',
    ],
    zh: [
      '两张网络共用一个掩码。中奖彩票恢复保留下来的原始权重，对照组则给同一批连接重新初始化。',
      '每轮剪掉当前剩余权重中的 p 这一比例。不计整数舍入时，保留数量按等比数列变化。',
      '用幸存数除以原始数，再取补集得到稀疏率。每轮按剩余数量的固定比例剪，实际剪掉的个数越来越少。',
    ],
  },
  'reconciling-modern-machine-learning-practice': {
    en: [
      'Among exact fits, choose the shortest coefficient vector. The displayed inverse exists when the feature matrix has full row rank.',
      'Project the labels onto each left singular vector. A small singular value can make even a modest projection expensive in squared norm.',
    ],
    zh: [
      '在精确拟合的解中挑系数向量最短的一个。特征矩阵行满秩时，式中的逆矩阵才存在。',
      '把标签投影到每个左奇异向量上。若相应奇异值很小，即使投影不大，也会显著放大解的范数平方。',
    ],
  },
  'model-agnostic-meta-learning-fast': {
    en: [
      'Make one task-specific update using only that task’s support examples. All tasks start from the same θ.',
      'Test each adapted model on its own query examples. Their combined loss judges the usefulness of the common starting point.',
      'Differentiate through the support update. Its Jacobian includes the support loss Hessian, which changes the direction of the query gradient passed back.',
    ],
    zh: [
      '只用该任务的支持样本做一次专属更新。各个任务都从同一个 θ 出发。',
      '用各自的查询样本测试更新后的模型。把这些损失相加，评价共同起点是否好用。',
      '求导要穿过支持集更新。该更新的雅可比矩阵包含支持集损失的海森矩阵，会影响传回的查询梯度方向。',
    ],
  },
  'overcoming-catastrophic-forgetting-neural-networks': {
    en: [
      'At the old solution, square each coordinate’s log-probability derivative and average. This diagonal Fisher estimate measures sensitivity locally.',
      'Add a separate quadratic cost for moving each parameter away from its old value. A larger importance F makes a deviation costlier.',
      'With one new quadratic centered at b and an old solution a, setting the derivative to zero gives a weighted average of the two centers.',
    ],
    zh: [
      '在旧解处，把每个坐标的对数概率导数平方再求平均。这个对角费舍尔估计衡量局部敏感性。',
      '每个参数偏离旧值都要加一项二次代价。重要性 F 越大，同样的偏离代价越高。',
      '新任务是中心为 b 的单位曲率二次损失，旧解为 a。令导数为零，就得到两中心的加权平均值。',
    ],
  },
  'neural-ordinary-differential-equations': {
    en: [
      'The differential equation specifies velocity. Euler’s method freezes that velocity for a short interval h and adds the resulting displacement.',
      'Start the adjoint at the terminal loss gradient. Integrate backward, using the transpose of the state Jacobian to transport that sensitivity.',
      'Accumulate the local parameter effects along the trajectory. This form assumes the initial state is fixed and the loss depends on parameters through the terminal state.',
    ],
    zh: [
      '微分方程给出速度。欧拉法在短区间 h 内固定这次速度，把算出的位移加到状态上。',
      '伴随量从终点损失梯度开始。反向积分时，利用状态雅可比矩阵的转置传递敏感度。',
      '沿轨迹累积参数的局部影响。这个写法假定初态固定，损失只通过终态依赖参数。',
    ],
  },
} satisfies EquationNotes;
