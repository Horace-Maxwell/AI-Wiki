import { t, type Review } from './review';

export default {
  id: 'denoising-diffusion-probabilistic-models',
  edition: 'arXiv 2006.11239v2',
  fullText: 'https://arxiv.org/pdf/2006.11239v2',
  question: t(
    'Why train a picture generator to predict noise?',
    '想让模型画画，为什么却教它猜噪声？',
  ),
  baseline: t(
    'Start with an image and gradually replace signal with Gaussian noise. You know exactly what you added. Now give a network the mixed image and the noise level, but hide the noise you drew. Every clean image can supply many such practice problems.',
    '拿一张图片，逐步用高斯噪声替换原信号。你知道自己加了什么。把混合后的图片和噪声等级交给网络，藏起刚才抽到的噪声。每张干净图都能出很多道这样的练习。',
  ),
  mechanism: t(
    'At step t, ᾱₜ is the product of the signal retention factors 1 − βᵢ through that step. A weighted sum of independent Gaussians is Gaussian. This lets you mix the clean image x₀ with one fresh standard normal draw ε to sample any training step directly. Fit a network εθ(xₜ,t) to predict that draw by squared error.',
    '到第 t 步，ᾱₜ 是前面各步保留系数 1 − βᵢ 的连乘。相互独立的高斯变量加权相加仍服从高斯分布。于是只抽一次标准正态噪声 ε，和干净图 x₀ 混合，就能直接抽到任意训练步的样本。用平方误差训练网络 εθ(xₜ,t) 预测这份噪声。',
  ),
  formula: String.raw`x_t=\sqrt{\bar\alpha_t}\,x_0+\sqrt{1-\bar\alpha_t}\,\epsilon`,
  walk: t(
    'Let one pixel be 0.5, take ᾱₜ = 0.64 and suppose ε = −1. The mixed pixel is 0.8 × 0.5 − 0.6 = −0.2. If the network guesses −0.75, its squared error is 0.0625. Solving the mixture for the clean pixel gives (−0.2 + 0.45)/0.8 = 0.3125. A noise error becomes a reconstruction error.',
    '设一个像素为 0.5，取 ᾱₜ = 0.64，抽到 ε = −1。混合后是 0.8 × 0.5 − 0.6 = −0.2。网络若猜 −0.75，平方误差为 0.0625。用猜测值反解原像素，得到 (−0.2 + 0.45)/0.8 = 0.3125。噪声猜偏了，重建也会偏。',
  ),
  experiment: t(
    'On CIFAR-10 without class labels, the authors compare what the network predicts and how errors at different times are weighted. The original schedule uses 1,000 steps. They used a TPU v3-8 and measured FID on 50,000 generated images. FID compares the means and covariances of image features to those of a reference collection.',
    '作者在不用类别标签的 CIFAR-10 上，改变网络预测的对象和各时刻误差的权重。原方案用 1,000 步。实验使用 TPU v3-8，生成 50,000 张图片计算 FID。这项指标比较生成图和参考图像集合在特征空间里的均值与协方差。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What should the network predict?', '让网络猜什么？'),
    metric: t('FID against training images', '相对训练图像的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('Mean · learned', '均值 · 学方差'), 23.69],
      [t('Mean · fixed', '均值 · 定方差'), 13.22],
      [t('Noise · fixed', '噪声 · 定方差'), 13.51],
      [t('Noise · simple', '噪声 · 简化'), 3.17],
    ],
    pair: [2, 3],
    at: t(
      'Table 2, selected rows. The first three use the variational objective. Learned and fixed refer to the reverse covariance. Simple uses unweighted noise prediction.',
      '表 2 选取的几行。前三行用变分目标，学方差与定方差指反向过程的协方差设置。简化行采用不另加时间权重的噪声预测。',
    ),
  },
  interpretation: t(
    'With the original objective and fixed covariance, changing the target alone moves 13.22 to 13.51. The large drop comes in the simple-loss row. The reference images matter too. For the 3.17 model the authors report 5.24 against the test set. Match the reference before comparing across papers.',
    '原目标、固定协方差下，只换预测对象，13.22 变成了 13.51。大幅下降出现在简化损失那一行。参考图片也重要。同一个 3.17 的模型，对测试集算得到 5.24。跨论文比较前先对齐参考集。',
  ),
  caveat: t(
    'Many clean images and noise draws could produce the same input. Squared loss rewards the conditional mean prediction, so a single call cannot recover the particular original in general. Generation starts from noise and repeatedly samples reverse transitions. Drawing an arbitrary training step in one go does not make that reverse chain one step long.',
    '许多原图和噪声组合都可能得到同一输入。平方损失鼓励预测条件均值，通常无法靠一次调用找回那张特定原图。生成从噪声出发，反复采样反向转移。训练时可以一步抽到任意时刻，生成时仍有一整条反向链要走。',
  ),
  next: {
    title: 'Improved Denoising Diffusion Probabilistic Models',
    url: 'https://proceedings.mlr.press/v139/nichol21a/nichol21a.pdf',
    where: t('Nichol and Dhariwal, ICML 2021, introduction', 'Nichol 与 Dhariwal，ICML 2021，引言'),
    lesson: t(
      'Learn the reverse variances with a different parameterization and a hybrid loss. The authors report useful samples with as few as 50 network calls in their setting. The poor learned-variance row above cannot rule out other ways to learn it.',
      '改用另一种参数化和混合损失学习反向方差。作者报告在他们的设置下少至 50 次网络调用也能得到有用的样本。上面学方差那行成绩差，不能据此排除其他学法。',
    ),
  },
  checks: [
    [
      t('Why take square roots of the two weights?', '为什么两个系数都要开平方？'),
      t(
        'Variance scales with the square of the coefficient. A standard normal multiplied by √(1 − ᾱₜ) contributes variance 1 − ᾱₜ.',
        '方差按系数的平方缩放。标准正态乘上 √(1 − ᾱₜ)，贡献的方差就是 1 − ᾱₜ。',
      ),
    ],
    [
      t(
        'At tiny ᾱₜ, what makes the direct reconstruction fragile?',
        'ᾱₜ 很小时，直接反解原图为什么不稳？',
      ),
      t(
        'You divide the remaining signal by √ᾱₜ. A small error in estimated noise can get amplified. This is a reason to check performance at several noise levels.',
        '剩下的信号要除以 √ᾱₜ，噪声估计的一点小误差就可能被放大。所以要在多个噪声等级检查表现。',
      ),
    ],
  ],
  locations: t(
    'Eq. 4 and Eq. 14, Algorithms 1–2, §4 and Tables 1–2. Hardware and sample counts are on PDF pages 14–15.',
    '式 4 和式 14、算法 1–2、第 4 节、表 1–2。硬件和样本量见 PDF 第 14–15 页。',
  ),
} satisfies Review;
