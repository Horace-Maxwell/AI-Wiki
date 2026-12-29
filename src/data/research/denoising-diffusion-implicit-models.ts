import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'denoising-diffusion-implicit-models',
  edition: 'ICLR 2021 · arXiv 2010.02502v4',
  fullText: 'https://arxiv.org/pdf/2010.02502v4',
  question: t('Can the same denoiser take a shorter route home?', '同一个去噪器能不能抄近路回去？'),
  baseline: t(
    'A network trained to estimate noise at different levels is asked a local question. Training it on noisy images at those levels does not uniquely specify the path connecting them. DDIM exploits that freedom to revisit fewer noise levels at sampling time.',
    '训练网络估计不同程度的噪声，问的是各时刻的局部问题。各时刻带噪图的训练分布并未唯一规定怎样把它们连成路径。DDIM 利用这一自由度，在采样时只走部分噪声级。',
  ),
  mechanism: t(
    'Use α for cumulative retained signal power as in this paper. Estimate the clean sample from xₜ and the predicted noise ε. For an earlier time s with larger α, combine the clean estimate and the same noise direction at new weights. The displayed rule sets the fresh noise coefficient to zero. Other choices allocate some variance to a new random draw.',
    '按本文记号，α 指累积保留的信号功率。从 xₜ 和预测噪声 ε 还原干净样本的估计。回到 α 更大的较早时刻 s，用新权重组合干净估计和同一噪声方向。下式将新噪声系数置零。其他选择会把部分方差分给新的随机抽样。',
  ),
  formula: String.raw`\begin{aligned}\hat x_0&=\frac{x_t-\sqrt{1-\alpha_t}\epsilon}{\sqrt{\alpha_t}}\\x_s&=\sqrt{\alpha_s}\hat x_0+\sqrt{1-\alpha_s}\epsilon\end{aligned}`,
  walk: t(
    'Take xₜ = 1, αₜ = 0.25 and ε = 0. Then the clean estimate is 2. Jump to αₛ = 0.81 and obtain 1.8. At αₛ = 1 the noise term vanishes. The interactive example changes ε so that both terms matter.',
    '取 xₜ = 1、αₜ = 0.25、ε = 0，干净估计为 2。跳到 αₛ = 0.81 得 1.8。αₛ = 1 时噪声项消失。演示可以改 ε，让两项都起作用。',
  ),
  experiment: t(
    'Table 1 compares CIFAR-10 at 32 × 32 and CelebA at 64 × 64. Fix the number S of sampling steps and read across noise choices. On CIFAR-10, 50 steps give FID 4.67 with η = 0 versus 8.01 with η = 1. On CelebA, 20 steps give 13.73 and 26.03 respectively.',
    '表 1 比较 32 × 32 的 CIFAR-10 和 64 × 64 的 CelebA。固定采样步数 S，再看不同噪声选项。CIFAR-10 走 50 步，η = 0 的 FID 为 4.67，η = 1 为 8.01。CelebA 走 20 步，两项分别为 13.73 和 26.03。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much does shortening a deterministic path cost?', '确定性路径缩短要付多大代价？'),
    metric: t('CIFAR-10 FID', 'CIFAR-10 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('10 steps', '10 步'), 13.36],
      [t('20 steps', '20 步'), 6.84],
      [t('50 steps', '50 步'), 4.67],
      [t('100 steps', '100 步'), 4.16],
      [t('1000 steps', '1000 步'), 4.04],
    ],
    pair: [0, 4],
    at: t('Table 1, CIFAR-10, η = 0 row only', '表 1，CIFAR-10，只取 η = 0 行'),
  },
  interpretation: t(
    'Going from 10 to 20 steps reduces FID by 6.52. Going from 100 to 1,000 reduces it by 0.12. At 1,000 steps the distinct σ-hat stochastic baseline gives 3.17. The advantage depends on the budget and the variance convention.',
    '从 10 加到 20 步，FID 降 6.52。从 100 加到 1,000 步，只降 0.12。走 1,000 步时，另一种带帽 σ 的随机基线得 3.17。优势取决于预算和方差约定。',
  ),
  caveat: t(
    'A deterministic sampler still needs an initial random latent. Large jumps accumulate prediction error. A deterministic map need not have a numerically exact inverse.',
    '确定性采样仍要抽取初始随机隐变量。大跳步会积累预测误差。确定映射也未必能在数值上精确求逆。',
  ),
  next: {
    title: 'Denoising Diffusion Probabilistic Models',
    url: 'https://arxiv.org/pdf/2006.11239v2',
    guide: 'denoising-diffusion-probabilistic-models',
    where: t(
      'DDPM, Section 3 and the noise prediction parameterization',
      'DDPM 第 3 节的噪声预测参数化',
    ),
    lesson: t(
      'The DDPM reverse step can introduce fresh Gaussian noise. Keep the learned noise estimator fixed and compare what is drawn anew at each update.',
      'DDPM 的反向步可以引入新的高斯噪声。固定学到的噪声估计器，比较每次更新有哪些量重新抽取。',
    ),
  },
  checks: [
    [
      t('Why is αₜ = 0 excluded from the clean estimate?', '为什么求干净估计时要排除 αₜ = 0？'),
      t(
        'It would divide by zero. In this parameterization no signal coefficient remains to invert.',
        '分母会为零。这个参数化里已经没有可供反解的信号系数。',
      ),
    ],
    [
      t(
        'If the same starting noise gives the same image twice, is diversity gone?',
        '同一起始噪声两次生成同一张图，多样性消失了吗？',
      ),
      t(
        'No. Varying the initial draw can still produce many images. The deterministic claim fixes that draw.',
        '没有。换一份初始抽样仍能生成多种图片。确定性结论固定了这份抽样。',
      ),
    ],
  ],
  locations: t(
    'Equation 12 and the subsequence construction on pp. 5–6. Section 5.1 and Table 1.',
    '第 5–6 页公式 12 与子序列构造，第 5.1 节和表 1。',
  ),
  model: trace(
    'experiment',
    t('Which part of a jump depends on the estimated noise?', '跳步中的哪一项依赖估计噪声？'),
    t('Estimated noise ε', '估计噪声 ε'),
    t(
      'One coordinate, xₜ = 1, αₜ = 0.25, αₛ = 0.81 and η = 0. Change the estimate, keeping the noisy input fixed.',
      '只看一维，xₜ = 1，αₜ = 0.25，αₛ = 0.81，η = 0。固定带噪输入，只改估计值。',
    ),
    6,
    [-1.0, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0],
    {
      label: t('Clean estimate', '干净估计'),
      tex: String.raw`\frac{1-\sqrt{0.75}\cdot @x}{0.5}`,
      compute: (x) => (1 - Math.sqrt(0.75) * x) / 0.5,
    },
    {
      label: t('Signal term', '信号项'),
      tex: String.raw`0.9\cdot @a`,
      compute: (_x, a) => 0.9 * a,
    },
    {
      label: t('Earlier state', '较早状态'),
      tex: String.raw`@b+\sqrt{0.19}\cdot @x`,
      compute: (x, _a, b) => b + Math.sqrt(0.19) * x,
    },
  ),
} satisfies Review;
