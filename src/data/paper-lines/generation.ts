import type { EquationNotes } from './types';
export default {
  'auto-encoding-variational-bayes': {
    en: [
      'Draw latent codes from the encoder’s approximate posterior q. The first term rewards codes from which the decoder assigns the observed data high probability density or mass.',
      'Subtract the divergence from q to the prior. Together the two lines form a lower bound on log evidence. The remaining gap measures posterior approximation error.',
    ],
    zh: [
      '从编码器给出的近似后验 q 抽潜变量。若解码器据此给观测数据较高的概率密度或概率质量，第一项就较大。',
      '减去 q 相对先验的散度。两行合起来是对数证据的下界，与真实值之间的差距反映后验近似误差。',
    ],
  },
  'generative-adversarial-nets': {
    en: [
      'With equally likely sources and positive total density, the best discriminator assigns the real source its share of local density. Equal densities give one half.',
      'Substitute the ideal discriminator into the minimax objective. The divergence vanishes when the distributions agree, giving the minimum −log 4 in this idealization.',
    ],
    zh: [
      '两种来源机会相等且总密度为正时，最优判别器返回真实来源占局部总密度的比例。密度相等就得到一半。',
      '把理想判别器代入极小极大目标。两分布相同时散度为零，在这个理想条件下取得最小值 −log 4。',
    ],
  },
  'deep-unsupervised-learning-using-nonequilibrium': {
    en: [
      'Each forward step scales the previous value and adds an independent standard Gaussian draw. The square roots convert power fractions to amplitude multipliers.',
      'Multiply all the retained power factors up to time t. The coefficient on the original input is the square root of this product.',
    ],
    zh: [
      '前向每步先缩放旧值，再加一份独立的标准高斯噪声。开平方把功率比例换成振幅乘数。',
      '把截至 t 的所有功率保留因子相乘。原始输入前面的系数是这个乘积的平方根。',
    ],
  },
  'pixel-recurrent-neural-networks': {
    en: [
      'Pick an order for pixels and channels. The chain rule expresses the joint distribution as predictions conditioned on all earlier entries. It requires no independence assumption.',
      'Take negative base-two logs to turn the product into a sum of bit costs. Divide by the number of scalar color entries, three per RGB pixel.',
    ],
    zh: [
      '先给像素和通道排好顺序。链式法则把联合分布写成给定先前各项的条件预测之积，不要求各项独立。',
      '取以 2 为底的负对数，把乘积变成比特代价之和。分母是颜色标量的个数，一个 RGB 像素算三项。',
    ],
  },
  'wasserstein-gan': {
    en: [
      'Imagine pairing draws from two distributions without changing either side’s frequencies. Find the smallest achievable average distance over those pairings.',
      'Equivalently, maximize the average score difference over functions that cannot change faster than distance. A trained critic searches only within its own function family.',
    ],
    zh: [
      '想象给两个分布中的样本配对，同时保持两边原有的出现频率。比较各种配对下的平均距离，取其下确界。',
      '也可以在函数值变化不超过输入距离的函数中，求平均分差的上确界。实际训练的评价器只能在自己的函数族中寻找。',
    ],
  },
  'neural-discrete-representation-learning': {
    en: [
      'Locate the dictionary vector closest to the encoder output in squared distance. The index k identifies the discrete choice.',
      'Stop the gradient through the encoder output in this term. The selected dictionary vector learns to move toward it.',
      'Reverse the stop for the commitment term. The encoder now pays for drifting away from the selected code, with strength β.',
    ],
    zh: [
      '按平方距离找离编码器输出最近的字典向量。编号 k 就是离散选择。',
      '在这一项中，截断经过编码器输出的梯度，让选中的字典向量朝编码器输出靠近。',
      '承诺项把截断方向反过来。编码器偏离所选编码会受到惩罚，强度由 β 决定。',
    ],
  },
  'style-based-generator-architecture-generative': {
    en: [
      'Normalize one channel across its spatial sites by subtracting its mean and dividing by its nonzero standard deviation. Style then supplies a scale and a shift. Negative scale reverses the order of the values.',
    ],
    zh: [
      '一个通道内，沿空间位置减去均值，再除以非零标准差。之后由风格提供缩放和平移。缩放系数为负时，数值顺序会反转。',
    ],
  },
  'denoising-diffusion-probabilistic-models': {
    en: [
      'Start from a clean image x₀ and draw standard Gaussian noise. The cumulative retention sets the squared signal multiplier. Its complement sets the noise variance. This lets training jump directly to the chosen noise level.',
    ],
    zh: [
      '从干净图像 x₀ 和一份标准高斯噪声开始。累积保留量确定信号乘数的平方，余量确定噪声方差。训练就能直接跳到选定噪声等级。',
    ],
  },
  'denoising-diffusion-implicit-models': {
    en: [
      'Remove the predicted noise contribution from the noisy state. Divide by the positive signal coefficient to reconstruct the current estimate of the clean sample.',
      'Recombine that estimate and the same predicted noise at an earlier noise level. This deterministic version omits an additional random draw.',
    ],
    zh: [
      '从带噪状态中扣除预测噪声的贡献，再除以正的信号系数，得到此时对干净样本的估计。',
      '到更早的噪声等级，用新系数重组干净估计和同一份预测噪声。这个确定性版本不额外抽取随机噪声。',
    ],
  },
  'score-based-generative-modeling-through': {
    en: [
      'Differentiate log density with respect to the current sample coordinates. The resulting vector points locally toward increasing density when nonzero.',
      'Time runs backward. Multiply the corrected drift by a negative interval and add a fresh random increment scaled by g.',
      'The deterministic probability flow uses half the score correction. With the exact score and suitable regularity the marginal laws agree even though individual paths differ.',
    ],
    zh: [
      '对当前样本坐标求对数密度的梯度。非零时，这个向量指向局部密度上升的方向。',
      '时间向后推进。修正后的漂移乘一个负间隔，再加上由 g 缩放的新随机增量。',
      '确定性概率流只用一半的分数修正。分数精确且满足正则条件时，各时刻的边缘分布相同，单条轨迹却不同。',
    ],
  },
  'high-resolution-image-synthesis-latent': {
    en: [
      'Encode the image once. Apply the signal and noise schedule to the latent grid z, reducing the spatial work of the denoiser.',
      'Use the known noise draw as the training target. The denoiser also receives the time and an encoded conditioning input.',
      'Image features supply the queries. The two distinct projections of the condition supply keys for matching and values to read.',
      'Each image position compares its query with every text key. Scale by the square root of the head width, normalize across text and mix the values.',
    ],
    zh: [
      '先对图像编码。信号与噪声调度作用在潜网格 z 上，减少去噪器需要处理的空间位置。',
      '把已知的噪声样本当作监督目标。去噪器还接收时间和经过编码的条件输入。',
      '图像特征产生查询。对条件做两种不同的投影，分别得到用于匹配的键和供读取的值。',
      '每个图像位置把查询和全部文本键比较。除以头宽的平方根，沿文本方向归一化，再混合各个值。',
    ],
  },
  'classifier-free-diffusion-guidance': {
    en: [
      'Start with one conditional prediction. Add w copies of the difference between the conditional and unconditional predictions. At w = 0 only the conditional prediction remains.',
      'Regroup the same terms around the unconditional prediction. The new difference multiplier s is one larger than w. This explains why two settings can describe the same result.',
    ],
    zh: [
      '先取一份有条件预测，再加 w 份有条件与无条件预测的差值。w 为零时只剩有条件预测。',
      '围绕无条件预测重新组合相同各项。此时差值的乘数 s 比 w 多一，因此两种参数写法可以描述同一结果。',
    ],
  },
  'scalable-diffusion-models-transformers': {
    en: [
      'Each side holds I/p patches. A flattened patch contains p²C coordinates, so the projection matrix has that many rows and d columns.',
      'Arrange patches as rows, multiply by the same projection W, then add a position vector for each patch.',
      'Every token can score every other token and itself. Squaring the token count gives a fourth power in the side ratio. Other layer costs can scale differently.',
    ],
    zh: [
      '每边有 I/p 个块。每块拉平有 p²C 个坐标，所以投影矩阵有这么多行、d 列。',
      '把图块逐行排列，共用投影矩阵 W，再给每个图块加上自己的位置向量。',
      '各词元与全部词元逐一评分，包括自己。词元数再平方，就得到边长比的四次方。层内其他开销不一定按同一规律增长。',
    ],
  },
  'flow-matching-generative-modeling': {
    en: [
      'Follow a single fixed pair. At time zero the point is pure noise. At time one it equals the data sample plus a residual σ times the noise.',
      'Differentiate the straight path in time while holding the endpoints fixed. This pair’s velocity is constant across the interval.',
      'The network sees the time and the current point. Under squared error it learns the average target velocity of pairs compatible with that point and time.',
    ],
    zh: [
      '固定一对样本。零时刻是纯噪声，时刻一到达数据样本加上 σ 倍残留噪声的位置。',
      '固定样本对，对这条直线路径按时间求导。这个样本对的速度在整个时段内都相同。',
      '网络只看到时间和当前位置。在平方误差下，它学习在这一时刻可经过该点的样本对的平均目标速度。',
    ],
  },
  'adding-conditional-control-text-image': {
    en: [
      'The original block F stays frozen. A trainable copy receives the condition through the first zero-initialized layer. The second such layer controls what is added back.',
      'Reduce the output branch to one feature h and a weight w with no bias. At w = 0 the base output stays exactly four.',
      'When w starts at zero, the gradient reaching h vanishes. The weight itself can still change if h and the incoming derivative are both nonzero.',
    ],
    zh: [
      '原模块 F 保持冻结。条件经过第一个零初始化层送入可训练副本，第二个零初始化层控制加回原路径的内容。',
      '把输出分支简化成单个特征 h 和没有偏置的权重 w。w 为零时，基底输出仍恰好为四。',
      'w 起初为零，传到 h 的梯度也为零。只要 h 与传入导数都不为零，权重自身仍能更新。',
    ],
  },
} satisfies EquationNotes;
