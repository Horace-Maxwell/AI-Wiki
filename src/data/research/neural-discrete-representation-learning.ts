import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-discrete-representation-learning',
  edition: 'NeurIPS 2017 · arXiv 1711.00937v2',
  question: t(
    'How can a network learn through a nearest-code lookup?',
    '最近码字查表不能平滑求导，网络怎么学？',
  ),
  baseline: t(
    'A map can name a color by its nearest swatch. Moving the input a little leaves that name unchanged until a boundary is crossed. The ordinary derivative of the selection gives no useful direction inside a region. VQ-VAE trains the representation and the palette separately.',
    '色卡可以用最接近的色块给颜色命名。输入稍变，名称不动，直到跨过分界。区域内部，选择操作的普通导数给不出有用方向。VQ-VAE 分别训练表示与码本。',
  ),
  mechanism: t(
    'Let h be the encoder vector and eₖ its nearest code. The decoder receives eₖ. In the backward pass copy its input gradient to h with a straight-through estimate. A codebook penalty moves eₖ toward h. A commitment penalty weighted by β pulls h toward the selected code. The stop-gradient operation sg passes values forward and blocks gradients backward.',
    '记编码器向量为 h，最近码字为 eₖ。解码器收到 eₖ，反向时用直通估计把解码器输入梯度复制给 h。码本惩罚让 eₖ 靠近 h，乘 β 的承诺惩罚拉 h 靠近所选码字。停止梯度操作 sg 在前向传值，反向截断梯度。',
  ),
  formula: String.raw`\begin{aligned}k&=\arg\min_j\|h-e_j\|^2\\L_{\rm codes}&=\|\operatorname{sg}(h)-e_k\|^2\\&+\beta\|h-\operatorname{sg}(e_k)\|^2\end{aligned}`,
  walk: t(
    'For h = 1.6 and codes 0 and 2, squared distances are 2.56 and 0.16. Select 2. With β = 0.25, the commitment penalty is 0.04. Its derivative with respect to h is −0.2, moving h upward under descent. The codebook term gives a derivative of 0.8 on the selected code, moving it downward.',
    'h = 1.6，码字为 0 和 2，平方距离为 2.56、0.16，选 2。取 β = 0.25，承诺惩罚为 0.04。它对 h 的导数为 −0.2，梯度下降让 h 上升。码本项对选中码字的导数为 0.8，让它下降。',
  ),
  experiment: t(
    'The CIFAR-10 experiment uses the same broad autoencoder architecture while varying latent capacity. The authors evaluate after 250,000 Adam steps with batches of 128. VIMCO uses 50 samples in its objective. The paper labels the likelihoods as lower bounds. Expressed as negative log costs in bits per dimension, lower is better.',
    'CIFAR-10 实验沿用相同的自编码器主体结构，改变隐变量容量。Adam 每批 128，训练 250,000 步后评估。VIMCO 在目标中使用 50 个样本。作者说明似然是下界。换算成每维负对数比特成本，越低越好。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What did discrete codes cost on CIFAR-10?', '在 CIFAR-10 上换用离散码有多大代价？'),
    metric: t('Bits per dimension', '每维比特'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('VIMCO', 'VIMCO'), 5.14],
      [t('VQ-VAE', 'VQ-VAE'), 4.67],
      [t('VAE', 'VAE'), 4.51],
    ],
    pair: [0, 2],
    at: t('Section 4.1, likelihood-bound comparison', '第 4.1 节，似然界比较'),
  },
  interpretation: t(
    'VQ-VAE is 0.47 bits below VIMCO but 0.16 above the continuous VAE. Neither difference directly measures how many bits the raw code indices occupy. A learned prior can exploit dependence between neighboring codes.',
    'VQ-VAE 比 VIMCO 低 0.47 比特，比连续 VAE 高 0.16。两个差值都不直接代表原始码字索引的存储位数。学习得到的先验可以利用相邻码字间的依赖。',
  ),
  caveat: t(
    'Training initially holds the categorical prior uniform. The authors subsequently fit a PixelCNN prior for images. Good reconstruction does not guarantee useful samples from independent uniform codes. Straight-through gradients are biased approximations.',
    '训练先把类别先验固定为均匀分布，之后另为图像拟合 PixelCNN 先验。重建得好不保证独立均匀抽码能得到好图。直通梯度也是有偏近似。',
  ),
  next: {
    title: 'Auto-Encoding Variational Bayes',
    url: 'https://arxiv.org/pdf/1312.6114v11',
    guide: 'auto-encoding-variational-bayes',
    where: t(
      'Auto-Encoding Variational Bayes, Section 2.4 and Equation 9',
      '自编码变分贝叶斯，第 2.4 节和公式 9',
    ),
    lesson: t(
      'For Gaussian latents one can differentiate a continuous transformation of fixed noise. Compare that actual derivative with the substitute gradient used here.',
      '高斯隐变量可以对固定噪声的连续变换求导。对照这里用来替代查表导数的梯度。',
    ),
  },
  checks: [
    [
      t('At h = 1 which code is nearest?', 'h = 1 时哪个码字最近？'),
      t(
        'The distances tie. A deterministic tie rule chooses an index. The squared error is 1 either way.',
        '两个距离相同，需要确定的规则选索引。无论选哪个，平方误差都是 1。',
      ),
    ],
    [
      t('Why stop the gradient on one side of each penalty?', '为什么两个惩罚项各挡住一侧梯度？'),
      t(
        'It lets one term update the code and the other update the encoder. Without the stops, both parameters would receive both forces.',
        '一个项负责更新码字，另一个负责更新编码器。若不截断，两边都会同时收到两个项的作用。',
      ),
    ],
  ],
  locations: t(
    'Equations 1–3 and Figure 1, Sections 3.3 and 4.1.',
    '公式 1–3、图 1、第 3.3 与 4.1 节。',
  ),
  model: trace(
    'experiment',
    t('Where is the code boundary?', '两个码字在哪里交界？'),
    t('Encoder output h', '编码器输出 h'),
    t(
      'Two scalar codes, 0 and 2. Compare squared distances, then multiply the smaller one by β = 0.25. Equal distances give the same cost.',
      '标量码字为 0 和 2。比较平方距离，取较小值乘 β = 0.25。距离相同则代价相同。',
    ),
    8,
    [0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0],
    { label: t('Distance² to 0', '到 0 的平方距离'), tex: String.raw`@x^2`, compute: (x) => x * x },
    {
      label: t('Distance² to 2', '到 2 的平方距离'),
      tex: String.raw`(@x-2)^2`,
      compute: (x, _a) => (x - 2) ** 2,
    },
    {
      label: t('Commitment cost', '承诺代价'),
      tex: String.raw`0.25\min(@a,@b)`,
      compute: (_x, a, b) => 0.25 * Math.min(a, b),
    },
  ),
} satisfies Review;
