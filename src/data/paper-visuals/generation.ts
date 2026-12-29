import { lesson } from '../../lib/paper-picture';

export default {
  'auto-encoding-variational-bayes': lesson(
    'reparam',
    [
      'Keep the same noise draw of −2. The dot always lies two standard deviations left of the mean at 1.',
      'The curve’s width changes with σ. We match peak heights to compare shapes. Doubling σ quadruples the variance.',
      'Gold dashes show the standard normal. Both peaks are scaled to one. At σ = 1 the widths match, yet the shift of one in the means still costs half a nat of KL.',
    ],
    [
      '固定这次抽到的噪声 −2。蓝点始终在均值 1 左边两个标准差的位置。',
      '曲线宽度随 σ 变化。为了比较形状，图中峰高已对齐。σ 翻倍，方差变为四倍。',
      '金色虚线是标准正态分布，两条曲线的峰高都缩放到 1。σ = 1 时宽度相同，均值仍相差 1，因此 KL 散度还有半个纳特。',
    ],
  ),
  'generative-adversarial-nets': lesson(
    'adversary',
    [
      'Choose the source with a fair coin, then look in this bin. Blue and gold together occupy @a of all draws.',
      'Real data land here 60% of the time. Half the draws use real data, so blue always occupies 0.3 of the top bar.',
      'Condition on being in the bin by expanding the colored part to full width. The real share becomes @c.',
    ],
    [
      '先抛公平硬币选择来源，再看是否落入这个格子。蓝色和金色合起来占全部抽样的 @a。',
      '真实数据有 60% 落入此格。一半抽样来自真实数据，因此上条蓝段始终占 0.3。',
      '把有颜色的部分拉到整条宽度，相当于只看落在此格的样本。真实样本占比变为 @c。',
    ],
  ),
  'deep-unsupervised-learning-using-nonequilibrium': lesson(
    'accumulate',
    [
      'Every step retains 80% of the previous signal power factor. Column zero starts entirely blue.',
      'The gold tick marks the square root of each blue fraction. At two steps the power factor is 0.64 and the signal multiplier is 0.8.',
      'Independent noise contributions add in variance. The gold remainder is @c, conditional on the initial pixel.',
    ],
    [
      '每一步都把上一步的信号功率因子乘以 0.8。第零柱全部是蓝色。',
      '金色短线标出蓝色占比的平方根。走两步后，功率因子是 0.64，信号乘数是 0.8。',
      '独立噪声的方差可以相加。给定初始像素，金色余量就是条件方差 @c。',
    ],
  ),
  'pixel-recurrent-neural-networks': lesson(
    'rgbchain',
    [
      'Each blue tile adds a bit of surprise. Adding one tile halves the conditional probability of the observed blue value.',
      'Red and green already cost three bits together. Their factors multiply the blue probability by one eighth.',
      'Count tiles in all rows and divide by the three channels. The result is @c bits per dimension.',
    ],
    [
      '每个蓝格代表 1 比特信息量。再加一格，观测到该蓝色值的条件概率就减半。',
      '红绿两项合计已有 3 比特。它们的概率因子相乘，等于把蓝色概率乘以八分之一。',
      '数完三行格子，除以三个通道，得到每维 @c 比特。',
    ],
  ),
  'wasserstein-gan': lesson(
    'transport',
    [
      'The blue route keeps the height fixed. Going left or right by the same amount costs the same distance.',
      'The gold route pairs height 0.2 with 0.8. Its two perpendicular changes are the horizontal shift and 0.6.',
      'The detour adds @c for this pair. The full transport objective averages over pairs under a coupling.',
    ],
    [
      '蓝色路径保持高度不变。向左或向右移动相同的距离，代价相同。',
      '金色路径把高度 0.2 配到 0.8。两个相互垂直的位移分别是水平平移量和 0.6。',
      '这一对多走了 @c。完整的运输目标还要按耦合分布，对所有配对的代价求平均。',
    ],
  ),
  'neural-discrete-representation-learning': lesson(
    'codeboundary',
    [
      'The moving dot is the encoder output. Square the length of the blue segment to get the cost for code 0.',
      'Gold measures distance to code 2. Both squared distances agree at the dashed midpoint.',
      'Take a quarter of the smaller squared distance. At the boundary either code gives the same commitment cost.',
    ],
    [
      '移动的点是编码器输出。蓝段长度的平方是它到编码 0 的平方距离。',
      '金段量出到编码 2 的距离。在虚线中点处，两个平方距离相等。',
      '取较小平方距离的四分之一。在分界处任选一个编码，承诺损失都相同。',
    ],
  ),
  'style-based-generator-architecture-generative': lesson(
    'style',
    [
      'Start at the dashed bias of 5. The first normalized feature is −1, so the blue dot moves against the scale.',
      'The second feature is +1. Gold moves in the other direction and the midpoint stays at 5.',
      'The lower segment measures absolute separation. Negating the scale swaps the order without changing this distance.',
    ],
    [
      '从虚线标出的偏置 5 出发。第一个归一化特征是 −1，所以蓝点与缩放系数反向移动。',
      '第二个特征是 +1。金点反向移动，两点的中点始终为 5。',
      '下方线段量出两点的绝对间距。缩放系数取相反数，两点互换顺序，间距不变。',
    ],
  ),
  'denoising-diffusion-implicit-models': lesson(
    'deterministic',
    [
      'Subtract estimated noise from the fixed noisy input before dividing by 0.5. This gives a clean estimate of @a.',
      'The earlier signal coefficient is 0.9. The blue arrow ends at @b.',
      'Follow gold from the end of blue. The step reuses the noise estimate and draws no fresh noise because η is zero.',
    ],
    [
      '先从固定的带噪输入中扣去估计的噪声，再除以 0.5，得到干净样本估计 @a。',
      '较早时刻的信号系数为 0.9，蓝色箭头到达 @b。',
      '从蓝箭头末端沿金箭头走。这一步复用噪声估计，因为 η 为零，所以不再抽取新噪声。',
    ],
  ),
  'score-based-generative-modeling-through': lesson(
    'scorestep',
    [
      'The blue point marks the slope of the log density, −x/4. Its sign directs the update toward zero if you follow the score.',
      'The drift coefficient multiplies the score by −4. Wait for the sign of the time step before predicting movement.',
      'A negative time step brings the mean 10% closer to zero. A single noisy draw can still move the other way.',
    ],
    [
      '蓝点标出对数密度的斜率 −x/4。沿着这个方向走，就会靠近零。',
      '漂移系数等于分数乘以 −4。判断移动方向时还得看时间步长的符号。',
      '时间步长为负，均值到零点的距离缩短一成。单次带噪采样仍可能朝相反方向走。',
    ],
  ),
  'high-resolution-image-synthesis-latent': lesson(
    'latent',
    [
      'The pale frame represents 256 pixels per side. Divide the side by @x to get a latent side of @a.',
      'Count the area of the blue square in latent sites. Halving the side leaves a quarter as many sites.',
      'Every image site scores all 77 text slots. One head produces @c scores before normalization.',
    ],
    [
      '浅色框每边代表 256 个像素。边长除以 @x，得到潜空间边长 @a。',
      '蓝色方块的面积对应潜空间位置数。边长减半，位置数只剩四分之一。',
      '每个图像位置都与 77 个文本位置评分。归一化前，一个头要算 @c 个分数。',
    ],
  ),
  'classifier-free-diffusion-guidance': lesson(
    'guidance',
    [
      'Zero extra guidance still includes one copy of the gold gap. The software scale is @a.',
      'Stretch the 0.4 gap by that scale. The blue arrow spans @b units.',
      'Start the arrow at 0.2. Positive extra guidance pushes the endpoint past the conditional estimate of 0.6.',
    ],
    [
      '额外引导量为零时，仍会计入一份金色差值。软件中的缩放系数为 @a。',
      '把 0.4 的差值按这个系数拉伸，蓝箭头就跨过 @b 个单位。',
      '箭头从 0.2 出发。额外引导量为正时，终点会越过条件预测值 0.6。',
    ],
  ),
  'scalable-diffusion-models-transformers': lesson(
    'dit',
    [
      'Fit patches of side @x into a row of 32 sites. There are @a patches across.',
      'Count the cells on the left. Each patch supplies one token to this head.',
      'Each token compares with all tokens, including itself. Doubling patch side cuts the gold area by a factor of sixteen.',
    ],
    [
      '每个图像块的边长为 @x，一行共 32 个位置，可以排下 @a 个块。',
      '数左边的格子。这里每个块给注意力头提供一个词元。',
      '每个词元都和全部词元比较，包括自身。块边长翻倍，金色面积会缩到十六分之一。',
    ],
  ),
  'flow-matching-generative-modeling': lesson(
    'flowpair',
    [
      'The noise scale falls from 1 to 0.1. Some noise remains even at the end of this path.',
      'The fixed noise value is −2. Gold therefore points left, contributing @b.',
      'Blue adds three times the time coordinate. Each tenth of a time unit moves the endpoint right by 0.48.',
    ],
    [
      '噪声系数从 1 降到 0.1。这条路径即使走到终点，也保留了一点噪声。',
      '固定的噪声值是 −2，所以金箭头向左，贡献为 @b。',
      '蓝箭头加上时间坐标的三倍。时间每增加 0.1，终点就向右移动 0.48。',
    ],
  ),
  'adding-conditional-control-text-image': lesson(
    'control',
    [
      'At zero weight the branch contributes nothing, yet the input of 3 still multiplies the incoming derivative.',
      'Take a descent step of size 0.1. The new weight is @b. The gold dot moves left or right of zero with the sign of this weight.',
      'Send the same input through the updated branch and add the base value 4. A zero derivative leaves that value unchanged.',
    ],
    [
      '权重为零时，分支还没有输出贡献。但输入 3 仍会乘到传回的导数上。',
      '按学习率 0.1 做一次梯度下降。新权重为 @b。金点落在中央零刻度的左边或右边，分别对应负权重和正权重。',
      '让同一输入经过更新后的分支，再加上基底值 4。如果导数为零，这个值就保持不变。',
    ],
  ),
};
