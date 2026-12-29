import type { PredictionPrompt } from '../../lib/paper-prediction';
export default {
  'auto-encoding-variational-bayes': {
    a: 0.5,
    b: 1,
    prompt: {
      en: 'Widen a Gaussian until it matches the prior’s width. Keep its center one unit away. What happens to the KL penalty?',
      zh: '把高斯分布加宽到与先验同宽，中心仍相差一个单位。KL 惩罚怎样变？',
    },
    why: {
      en: 'Matching the width removes the variance penalty. The offset between the centers still costs half a nat. The particular noise sample changes the latent point but plays no part in this analytic KL.',
      zh: '宽度相同后，方差带来的惩罚消失了。中心的偏移仍要付出半个纳特。抽到的噪声会影响隐变量的取值，却不影响这里解析计算的 KL。',
    },
  },
  'generative-adversarial-nets': {
    a: 0.2,
    b: 0.6,
    prompt: {
      en: 'Real and generated samples are equally common overall. The generator sends more samples into this bin. Given a sample here, how likely is it to be real?',
      zh: '真样本和生成样本总体一样多。生成器把更多样本送进这个格子。落在这里的样本来自真实数据的概率怎样变？',
    },
    why: {
      en: 'The real mass stays at 0.6 while the generated mass catches up. Divide the real mass by their sum. Once they match, each source accounts for half the bin.',
      zh: '真实分布在这里的概率保持 0.6，生成分布逐渐追平。用真实概率除以两者之和。两者相等时，格子里一半样本来自真实数据。',
    },
  },
  'deep-unsupervised-learning-using-nonequilibrium': {
    a: 1,
    b: 5,
    prompt: {
      en: 'Start from a known pixel and add independent noise at every step. How does the spread of possible pixels change as the chain gets longer?',
      zh: '从一个已知像素出发，每步加入独立噪声。链条变长时，可能得到的像素值的方差怎样变？',
    },
    why: {
      en: 'Each step retains 0.8 of the previous variance and adds 0.2. Starting from zero gives 1 minus the retained fraction raised to the step count. The spread grows toward a ceiling.',
      zh: '每步保留原有方差的 0.8，再加 0.2。从零起步，方差等于 1 减去保留比例的步数次幂。它会逐渐逼近上限。',
    },
  },
  'pixel-recurrent-neural-networks': {
    a: 4,
    b: 1,
    prompt: {
      en: 'The blue channel becomes easier to predict by three bits. Red and green stay fixed. How does the cost per color dimension change?',
      zh: '蓝色通道更容易预测了，少花三比特。红、绿两通道不变，平均每个颜色维度的编码成本怎样变？',
    },
    why: {
      en: 'The chain rule turns a product of conditional probabilities into a sum of bit costs under a negative logarithm. Spread the three bits saved on blue over three channels to save one bit per dimension.',
      zh: '按链式法则把条件概率相乘，再取负对数，就得到各通道比特成本之和。蓝色省下的三比特摊到三个通道，平均每维省一比特。',
    },
  },
  'wasserstein-gan': {
    a: -0.6,
    b: 0.6,
    prompt: {
      en: 'Reverse the horizontal shift while keeping its length fixed. Does matching the wrong height cost more extra distance?',
      zh: '把水平位移反向，长度不变。配到错误高度所多走的距离怎样变？',
    },
    why: {
      en: 'The straight route uses the absolute shift. The slanted route uses its square and a fixed vertical gap. Reflecting both paths preserves both lengths and their difference.',
      zh: '直线路径取水平位移的绝对值，斜线路径用位移的平方和固定的竖直间隔来算。把两条路径同时镜像，长度和长度差都不变。',
    },
  },
  'neural-discrete-representation-learning': {
    a: 0.8,
    b: 1.2,
    prompt: {
      en: 'Slide the encoder output across the midpoint between codes zero and two. Stop equally far on the other side. What happens to commitment cost?',
      zh: '编码器输出跨过零与二两个码字的中点，停在另一侧等距处。承诺损失怎样变？',
    },
    why: {
      en: 'The chosen code jumps from zero to two. The distance to the nearest code is 0.8 at both ends, so squaring and multiplying by the same coefficient gives equal costs.',
      zh: '选中的码字从零跳到二。两端离最近码字都是 0.8，平方后再乘同一个系数，代价相等。',
    },
  },
  'style-based-generator-architecture-generative': {
    a: 3,
    b: -3,
    prompt: {
      en: 'Flip the sign of the style multiplier. Keep the brightness bias fixed. What happens to the absolute contrast of the two entries?',
      zh: '把风格乘数变号，亮度偏置保持不变。两个位置的绝对反差怎样变？',
    },
    why: {
      en: 'The entries trade places. The bright one becomes dark and the dark one bright. Subtracting them reverses the sign, which disappears when you take the absolute value.',
      zh: '两个位置互换了数值，亮处变暗、暗处变亮。相减所得的差变了号，取绝对值后这个区别就消失了。',
    },
  },
  'denoising-diffusion-probabilistic-models': {
    a: 0.4,
    b: 0.7,
    prompt: {
      en: 'The selected pixel starts positive and its fixed noise draw is negative. Give more power to that draw. Which way does the pixel move?',
      zh: '选中像素的初值为正，这次固定抽到的噪声为负。提高噪声功率，像素值往哪边走？',
    },
    why: {
      en: 'The clean contribution shrinks while the negative contribution grows in magnitude. The pixel crosses zero between these settings. A different draw could produce a different direction.',
      zh: '原像素的贡献变小，负噪声的贡献绝对值变大。两次设置之间，像素值跨过了零。换一份噪声，变化方向也可能不同。',
    },
  },
  'denoising-diffusion-implicit-models': {
    a: 0,
    b: 1,
    prompt: {
      en: 'Keep today’s noisy point fixed. Attribute more of it to positive noise. Where does this deterministic update put the earlier point?',
      zh: '固定当前带噪坐标，把其中更大一部分归给正噪声。确定性更新算出的前一时刻坐标怎样变？',
    },
    why: {
      en: 'The clean estimate falls as more noise is subtracted. The earlier step adds a little of that noise back, but its coefficient is smaller than the total subtraction in this example.',
      zh: '扣除更多噪声后，干净样本的估计值下降。回到较早时刻会加回一部分噪声，但在这个例子里，加回的量小于此前扣去的总量。',
    },
  },
  'score-based-generative-modeling-through': {
    a: -3,
    b: -1,
    prompt: {
      en: 'Move the starting point closer to zero from the left. After averaging out fresh noise, which way does the next coordinate move?',
      zh: '把起点从左侧移近零。对新抽取的噪声求平均后，下一步的坐标往哪边走？',
    },
    why: {
      en: 'The score points right for both starting points. This reverse step keeps 0.9 times the starting coordinate in expectation. A less negative input therefore gives a less negative mean.',
      zh: '两个起点的得分函数都指向右边。做一次反向更新后，坐标的期望是起始值的 0.9 倍。起点负得少一些，均值就更大一些。',
    },
  },
  'high-resolution-image-synthesis-latent': {
    a: 4,
    b: 8,
    prompt: {
      en: 'Double the spatial downsampling factor along both axes. The text still has 77 slots. What happens to the cross-attention score count?',
      zh: '两个空间轴的下采样倍数都翻倍，文本仍有 77 个位置。交叉注意力要计算的分数个数怎样变？',
    },
    why: {
      en: 'Each image side halves, leaving one quarter as many queries. Each query still sees all 77 text keys. Only one side of the attention matrix shrinks.',
      zh: '图像边长各减半，查询数只剩四分之一。每个查询仍对应全部 77 个文本键。注意力矩阵只有一个维度缩小。',
    },
  },
  'classifier-free-diffusion-guidance': {
    a: 0,
    b: 1,
    prompt: {
      en: 'The conditional prediction lies above the unconditional one. Turn on one extra unit of guidance. Which way does the estimate move?',
      zh: '有条件预测高于无条件预测。额外引导强度增加一个单位，估计值往哪边走？',
    },
    why: {
      en: 'At zero extra guidance the output already equals the conditional value. Another unit adds the full gap of 0.4 again. The result extends beyond the two predictions.',
      zh: '额外引导为零时，输出已经等于有条件预测。再加一个单位，就把两者相差的 0.4 又加了一遍，结果超出两个预测值之间的区间。',
    },
  },
  'scalable-diffusion-models-transformers': {
    a: 2,
    b: 4,
    prompt: {
      en: 'Double the side of each square patch on the same grid. How does the number of dense self-attention pairs change?',
      zh: '网格大小不变，方形图块边长翻倍。稠密自注意力中的配对数怎样变？',
    },
    why: {
      en: 'Each patch covers four times the area. Both the query count and the key count drop to a quarter, so the matrix has one sixteenth as many entries.',
      zh: '每块覆盖的面积变成四倍。查询数和键数都减到四分之一，相乘后矩阵元素只剩十六分之一。',
    },
  },
  'flow-matching-generative-modeling': {
    a: 0.4,
    b: 0.6,
    prompt: {
      en: 'Follow one training pair from a negative starting point toward a positive target. As time passes the midpoint, how does the interpolated coordinate change?',
      zh: '沿同一对训练样本，从负的起点走向正的目标。时间经过中点时，插值坐标怎样变？',
    },
    why: {
      en: 'The negative part loses magnitude while the positive part grows. Together they give a constant velocity of 4.8. Time advances by 0.2, so the coordinate advances by 0.96.',
      zh: '负项的绝对值减小，正项增大。两者合起来形成 4.8 的恒定速度。时间前进 0.2，坐标就前进 0.96。',
    },
  },
  'adding-conditional-control-text-image': {
    a: 0,
    b: 2,
    prompt: {
      en: 'A new branch starts with zero weight. Send a positive loss derivative through it. What happens to the combined output after one gradient step?',
      zh: '新分支的初始权重为零。传入一个正的损失导数。走一步梯度下降后，合并输出怎样变？',
    },
    why: {
      en: 'The feature is positive, so the weight gradient is positive too. Gradient descent subtracts it after scaling. The weight becomes negative and the branch now subtracts from the base output.',
      zh: '特征为正，权重梯度也为正。梯度下降减去按学习率缩放的梯度，权重就变成负数，新分支开始从基础输出中扣去一部分。',
    },
  },
} satisfies Record<string, PredictionPrompt>;
