import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'deep-unsupervised-learning-using-nonequilibrium',
  edition: 'ICML 2015 · arXiv 1503.03585v8',
  fullText: 'https://arxiv.org/pdf/1503.03585v8',
  question: t('Why destroy a picture in so many small steps?', '为什么要分许多小步把图片弄乱？'),
  baseline: t(
    'Mix every pixel with a little noise and the original neighborhood is still recognizable. Replace the whole image with noise in one jump and the reverse conditional must describe every possible image at once. The 2015 paper builds a sequence of easier reverse problems.',
    '每个像素只混进一点噪声，原来的局部结构还认得出来。若一步把整张图换成噪声，反向条件分布就得一次描述所有可能的图片。2015 年的论文把它拆成一连串局部逆问题。',
  ),
  mechanism: t(
    'A fixed forward Markov chain gradually approaches a simple reference distribution. In the Gaussian case step t retains a factor √(1 − βₜ) of the previous value and adds fresh independent noise of variance βₜ. Learn reverse transitions conditioned on time and the current corrupted state. A variational lower bound compares the reverse chain with the forward posteriors.',
    '固定的前向马尔可夫链逐渐接近简单参考分布。高斯情形下，第 t 步保留旧值的 √(1 − βₜ) 倍，再加入方差 βₜ 的独立新噪声。反向转移根据时间和当前受扰状态学习。变分下界把反向链与前向过程的后验逐步比较。',
  ),
  formula: String.raw`\begin{aligned}x_t&=\sqrt{1-\beta_t}\,x_{t-1}+\sqrt{\beta_t}\epsilon_t\\\bar\alpha_t&=\prod_{s=1}^t(1-\beta_s)\end{aligned}`,
  walk: t(
    'Take two steps with β = 0.2. The mean conditional on the starting pixel is multiplied by √0.8 twice, leaving 0.8 of the initial value. The first noise variance shrinks to 0.8 × 0.2 before the second contributes 0.2. Total conditional variance is 0.36. Adding 0.2 twice without the shrinkage would overshoot.',
    '用 β = 0.2 连走两步。给定起点的均值乘两次 √0.8，剩原值的 0.8。第一份噪声方差先缩成 0.8 × 0.2，再加入第二份 0.2，总条件方差为 0.36。直接把两份 0.2 相加就偏大了。',
  ),
  experiment: t(
    'Table 2 reports a Dead Leaves comparison in bits per pixel for synthetic images with occluding shapes. Table 1 identifies the diffusion entry as a bound. A different block estimates MNIST likelihood with a Parzen window, giving 317 ± 2.7 bits for diffusion and 325 ± 2.9 for the adversarial network. The two blocks use different units and estimators.',
    '表 2 对遮挡图形构成的合成 Dead Leaves 图片按每像素比特比较。表 1 说明扩散这一项是下界。另一部分用 Parzen 窗估计 MNIST 似然，扩散为 317 ± 2.7 比特，对抗网络为 325 ± 2.9 比特。两部分单位和估计方法都不同。',
  ),
  comparison: {
    kind: 'reported',
    title: t('What is the reported gap on overlapping shapes?', '遮挡图形上的报告差距是多少？'),
    metric: t('Log likelihood in bits per pixel', '每像素对数似然（比特）'),
    unit: '',
    precision: 3,
    direction: 'higher',
    rows: [
      [t('MCGSM', 'MCGSM'), 1.244],
      [t('Diffusion bound', '扩散下界'), 1.489],
    ],
    pair: [0, 1],
    at: t(
      'Table 2, Dead Leaves entries, with bound identified in Table 1',
      '表 2 的 Dead Leaves 项，下界见表 1',
    ),
  },
  interpretation: t(
    'The difference is 0.245 bits per pixel on this scale. The sign convention is log likelihood, so larger values are preferred. A negative log likelihood plot would reverse the preferred direction.',
    '按这个口径每像素相差 0.245 比特。这里用对数似然，越大越好。若改画负对数似然，优劣方向就会反过来。',
  ),
  caveat: t(
    'The local approximation is most plausible for small perturbations. Many reverse transitions cost many network evaluations. The bark repair in Figure 5 illustrates a possible completion. It cannot measure how often the missing patch is recovered correctly.',
    '小扰动下局部近似更合理，但反向步数多就要反复计算网络。图 5 的树皮修补展示了一种补法，不能据此估计真实缺块的还原成功率。',
  ),
  next: {
    title: 'Denoising Diffusion Probabilistic Models',
    url: 'https://arxiv.org/pdf/2006.11239v2',
    guide: 'denoising-diffusion-probabilistic-models',
    where: t('DDPM, Section 3 and Equations 10–12', 'DDPM 第 3 节、公式 10–12'),
    lesson: t(
      'DDPM rewrites the Gaussian reverse mean using an estimate of the injected noise. Expand the two forward steps above before reading its direct sampling formula for a noisy time point.',
      'DDPM 用注入噪声的估计重写高斯反向均值。先展开上面两步，再读它直接采样某个带噪时刻的公式。',
    ),
  },
  checks: [
    [
      t('Does the original pixel disappear after two steps?', '两步后起点像素就消失了吗？'),
      t(
        'No. Its coefficient is 0.8 in the example. Random noise can hide a signal without setting the coefficient to zero.',
        '没有。例子里的系数还有 0.8。噪声可以盖住信号，并不需要把系数降到零。',
      ),
    ],
    [
      t('Why can the noise variances be added?', '噪声方差为什么可以相加？'),
      t(
        'The fresh noises are independent. Scale the earlier noise first, then the covariance term vanishes.',
        '各步新噪声相互独立。先把旧噪声按比例缩放，协方差交叉项为零。',
      ),
    ],
  ],
  locations: t(
    'Gaussian and binomial kernels on pp. 4–5, Section 2.2, Tables 1–2 and Figure 5. Reading copy is arXiv v8.',
    '第 4–5 页的高斯与二项核，第 2.2 节、表 1–2 和图 5。核读预印本第 8 版。',
  ),
  model: trace(
    'experiment',
    t('How much noise has accumulated?', '噪声累积了多少？'),
    t('Forward steps', '前向步数'),
    t(
      'A scalar chain starts at a known pixel. Use β = 0.2 at every step and independent standard normal draws. The zero-step case is the untouched input.',
      '从一个已知像素开始，每步取 β = 0.2，独立抽标准正态噪声。第零步就是原输入。',
    ),
    2,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    {
      label: t('Signal power factor', '信号功率系数'),
      tex: String.raw`0.8^{@x}`,
      compute: (x) => 0.8 ** x,
    },
    {
      label: t('Mean coefficient', '均值系数'),
      tex: String.raw`\sqrt{@a}`,
      compute: (_x, a) => Math.sqrt(a),
    },
    {
      label: t('Conditional variance', '条件方差'),
      tex: String.raw`1-@a`,
      compute: (_x, a, _b) => 1 - a,
    },
  ),
} satisfies Review;
