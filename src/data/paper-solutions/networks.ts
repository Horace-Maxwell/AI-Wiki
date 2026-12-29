import type { StepSolution } from './types';
export default {
  'neural-networks-physical-systems-emergent': {
    answer: {
      en: 'With symmetric connections, no self-coupling and one unit updated at a time, an update that follows its local field can lower the energy. If the cue starts in the stored pattern’s basin, the network can recover it. Other stable states can attract it too.',
      zh: '连接对称、没有自连接且每次只更新一个单元时，顺着局部场更新能让能量下降。若线索落在所存模式的吸引域中，网络就可能恢复它。其他稳定状态也可能把它吸走。',
    },
    to: 'research',
  },
  'learning-representations-back-propagating-errors': {
    answer: {
      en: 'For a square and a linear branch, the slopes at their shared input u are twice u and three. Add them before multiplying by the slope of u with respect to w. Forgetting either path changes the answer.',
      zh: '平方支路和线性支路在共用输入 u 处的斜率分别是 u 的两倍和三。先把它们相加，再乘 u 对 w 的斜率。漏掉任何一条路径，答案就变了。',
    },
    math: 'u=2w,\\quad \\frac{d(u^2+3u)}{dw}=(2u+3)2=8w+6',
    to: 'try',
  },
  'approximation-superpositions-sigmoidal-function': {
    answer: {
      en: 'An approximation theorem says suitable weights exist under stated conditions, here for a continuous target on a compact domain. You still need to choose a width, obtain informative examples and find weights. A discontinuous jump also falls outside that uniform guarantee.',
      zh: '逼近定理在给定条件下说明合适的权重存在，这里讨论紧集上的连续目标。网络多宽、样本怎么取、权重怎么找，还得另行解决。带跳跃的不连续函数也超出了这个一致逼近保证。',
    },
    to: 'research',
  },
  'long-short-term-memory': {
    answer: {
      en: 'Multiply the local derivatives along the path. Even a small deviation from one compounds over a long chain. The memory path in LSTM was designed to carry error more steadily. The example isolates just one path with a constant factor.',
      zh: '沿路径把局部导数连乘。每一步只偏离一丁点，长链上也会积累。LSTM 的记忆路径旨在更稳定地传递误差。这里单独看一条乘数固定的路径。',
    },
    math: '0.99^{100}\\approx0.366,\\qquad 1.01^{100}\\approx2.705',
    to: 'model',
  },
  'gradient-based-learning-applied-document': {
    answer: {
      en: 'With no padding and stride one, a square filter five pixels wide has four fewer starting positions than the image width along each axis. The same weights serve every position. Enlarging the image changes the number of uses, while the filter’s parameter count stays fixed.',
      zh: '不填充、步幅为一时，边长五个像素的方形滤波器在每个轴上的起点数，比图像边长少四。每个位置复用相同的权重。图像变大，使用次数增多，滤波器参数量不变。',
    },
    math: 'N_{\\rm uses}=(n-5+1)^2',
    to: 'model',
  },
  'reducing-dimensionality-data-neural-networks': {
    answer: {
      en: 'For points on a parabola, store x and decode the missing height by squaring it. In this example, a decoder that always restores height zero misses by the square of x, giving a fourth-power squared error.',
      zh: '对抛物线上的点，只存 x，解码时用平方恢复高度。算例中若解码器总把高度还原为零，偏差是 x 的平方，误差再平方就成了四次方。',
    },
    math: 'D(x)=(x,x^2),\\quad (x^2-0)^2=x^4',
    to: 'model',
  },
  'understanding-difficulty-training-deep-feedforward': {
    answer: {
      en: 'In a centered, nearly linear layer, keeping forward variance steady suggests the reciprocal of the input width. Propagating gradients backward suggests the reciprocal of the output width. Glorot initialization uses the reciprocal of the average width as a compromise.',
      zh: '在近似线性、信号已居中的一层里，想稳住前向方差，权重方差宜取输入宽度的倒数。反向传梯度则指向输出宽度的倒数。Glorot 初始化折中，取两个宽度平均值的倒数。',
    },
    math: '\\operatorname{Var}(W)=\\frac{2}{n_{\\rm in}+n_{\\rm out}}',
    to: 'model',
  },
  'imagenet-classification-deep-convolutional-neural': {
    answer: {
      en: 'With distinct scores, the correct class can slip to fifth place and still count as a hit. The fifth rival to pass it pushes it to sixth. A binary top-five score hides rank changes on either side of the boundary.',
      zh: '各分数互不相同时，正确类别掉到第五名仍算命中。第五个对手超过它，它才退到第六。前五名命中与否这个二值指标，看不出界线同侧的名次变化。',
    },
    math: 'e_5=\\mathbf1[\\mathrm{rank}>5]',
    to: 'model',
  },
  'difficulty-training-recurrent-neural-networks': {
    answer: {
      en: 'Norm clipping scales the whole vector down only when its length exceeds the cap. Below the cap the multiplier is one. Once repeated multiplication has nearly erased a gradient, clipping it provides no missing signal.',
      zh: '范数裁剪只在向量长度超出上限时把整个向量缩短。低于上限，乘数就是一。反复连乘若已把梯度消磨得几乎不剩，裁剪也补不回信号。',
    },
    math: '\\lVert g_{\\rm clipped}\\rVert_2=\\min(\\lVert g\\rVert_2,c)',
    to: 'model',
  },
  dropout: {
    answer: {
      en: 'For a value of eight retained with probability p and otherwise set to zero, the spread is greatest when both outcomes are equally likely. Swapping the odds changes the mean but leaves the variance alone. This example uses no rescaling.',
      zh: '激活值八以概率 p 保留，否则归零。两种结果等可能时波动最大。对调概率会改变均值，方差却不变。这个算例没有额外缩放。',
    },
    math: '\\operatorname{Var}(Y)=64p(1-p)',
    to: 'model',
  },
  'adam-method-stochastic-optimization': {
    answer: {
      en: 'Start both averages at zero and apply the bias corrections. The first estimates become the gradient and its square. Dividing by the square root leaves mostly the sign when the gradient magnitude is much larger than epsilon. A zero gradient gives no update.',
      zh: '两种平均都从零开始并做偏差校正。首次估计分别是梯度和梯度的平方。除以平方根后，若梯度绝对值远大于稳定项，主要就剩下符号。零梯度不会引起更新。',
    },
    math: '\\Delta w_1=-\\eta\\,\\frac{g_1}{\\lvert g_1\\rvert+\\epsilon}',
    to: 'try',
  },
  'batch-normalization': {
    answer: {
      en: 'The batch mean and variance include that other example. Change it, and both the center and scale used on this one can change. This argument applies to a training batch. Inference with fixed stored statistics behaves differently.',
      zh: '批均值和方差都用到了另一个样本。换掉它，当前样本用的中心和尺度都可能变。这里说的是训练批次。推理时如果使用固定的统计量，情况就不同了。',
    },
    math: '\\hat x_i=\\frac{x_i-\\mu_B}{\\sqrt{\\sigma_B^2+\\epsilon}}',
    to: 'model',
  },
  'delving-deep-rectifiers': {
    answer: {
      en: 'For a symmetric input to a standard rectifier, the negative half disappears, halving the second moment. A negative slope a retains some of it. Use the retained fraction to set the variance at fan-in n. Second moment and variance can differ after rectification.',
      zh: '标准整流函数截掉对称输入的负半边，二阶矩减半。负半轴斜率 a 能保留一部分。用保留的比例和输入数 n 确定权重方差。整流以后，二阶矩和方差可能不同。',
    },
    math: '\\operatorname{Var}(W)=\\frac{2}{n(1+a^2)}',
    to: 'model',
  },
  'deep-residual-learning-image-recognition': {
    answer: {
      en: 'With a shape-preserving identity shortcut, the input itself reaches the sum. A zero branch leaves the sum equal to the input before activation. On the reverse pass the shortcut contributes an identity term even if the learned branch has a small derivative.',
      zh: '若形状不变且捷径是恒等映射，输入本身就能到达加法节点。分支为零，激活前的和就等于输入。回传时，哪怕学习分支的导数很小，捷径仍贡献一个恒等项。',
    },
    math: 'y=x+F(x),\\quad J_y=I+J_F',
    to: 'try',
  },
  'layer-normalization': {
    answer: {
      en: 'Average the chosen feature dimensions in one row. Changing one entry can affect every normalized feature in that row, but a different row supplies none of its statistics. The example normalizes all three features together.',
      zh: '对同一行里选定的特征维度求平均。改一个值，整行的归一化结果都可能变，另一行却不参与这次统计。例子里三个特征一起算。',
    },
    math: '\\mu=\\frac{1+3+x}{3}',
    to: 'model',
  },
  'distilling-knowledge-neural-network': {
    answer: {
      en: 'A single correct class gives no ordering among the alternatives. The teacher’s softened probabilities show which wrong answers look plausible. Train the student to match those probabilities and check whether the extra information helps on new examples.',
      zh: '只有一个正确标签，看不出其他选项的次序。老师软化后的概率能显示哪些错误答案更像真的。让学生拟合这些概率，再用新样本检查这些额外信息有没有帮助。',
    },
    math: 'q_i=\\frac{e^{z_i/T}}{\\sum_j e^{z_j/T}},\\quad T>0',
    to: 'model',
  },
  'lottery-ticket-hypothesis': {
    answer: {
      en: 'Each round keeps four fifths of what survived the previous round. After three rounds a little over half remains. This counts connections only. You would still need to retrain the surviving subnetwork to measure its quality.',
      zh: '每轮都保留上一轮剩余连接的五分之四。三轮后还剩一半多一点。这里只数连接。子网络好不好用，还要把留下的部分重新训练再测。',
    },
    math: '0.8^3=0.512',
    to: 'model',
  },
  'reconciling-modern-machine-learning-practice': {
    answer: {
      en: 'An input direction with singular value s shrinks its coefficient by s on the way to the prediction. Fitting a unit target component requires a coefficient of one over s. A tiny s therefore amplifies even a small amount of label noise.',
      zh: '奇异值为 s 的输入方向，会把系数乘上 s 才送到预测端。要拟合大小为一的目标分量，系数就得取 s 的倒数。s 很小时，少量标签噪声也会被放大。',
    },
    math: '\\lVert w\\rVert_2=\\sqrt{1+s^{-2}}\\quad(s>0)',
    to: 'model',
  },
  'model-agnostic-meta-learning-fast': {
    answer: {
      en: 'Choose an initial parameter that will score well on fresh query examples after it has adapted to the support examples. Differentiate through the inner step. In the quadratic example that step multiplies sensitivity to the starting point by one minus the inner rate.',
      zh: '选起点时，看模型用支持集适应一步之后，在新的查询集上表现如何。求导要穿过内层更新。二次损失算例里，这一步让更新结果对起点的敏感度乘上一减内层学习率。',
    },
    math: "\\theta'=\\theta-\\alpha(\\theta-4),\\quad \\frac{d\\theta'}{d\\theta}=1-\\alpha",
    to: 'model',
  },
  'overcoming-catastrophic-forgetting-neural-networks': {
    answer: {
      en: 'The old-task penalty pulls the new optimum toward the protected value. With equally strong quadratic terms, the best compromise lies halfway between two and eight. In the full method each parameter can have a different importance.',
      zh: '旧任务的惩罚把新最优点拉向受保护的旧值。两个二次项一样强时，折中点就在二和八的正中间。完整方法里，每个参数的重要程度可以不同。',
    },
    math: 'w^*=\\frac{8+2\\lambda}{1+\\lambda}',
    to: 'model',
  },
  'neural-ordinary-differential-equations': {
    answer: {
      en: 'One Euler step for exponential decay multiplies the current value by one minus the step length. After n equal steps to time one, compare the product with the exact exponential. For large n, halving the step roughly halves the error.',
      zh: '对指数衰减走一步欧拉法，就是把当前值乘以一减步长。等分 n 步走到时刻一，拿连乘积和精确指数值比较。n 较大时，步长减半，误差也近似减半。',
    },
    math: 'e_n=\\left\\lvert(1-1/n)^n-e^{-1}\\right\\rvert',
    to: 'model',
  },
} satisfies Record<string, StepSolution>;
