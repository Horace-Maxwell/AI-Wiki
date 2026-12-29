import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'score-based-generative-modeling-through',
  edition: 'ICLR 2021 · arXiv 2011.13456v2',
  fullText: 'https://arxiv.org/pdf/2011.13456v2',
  question: t(
    'If noise spreads ink out, what pulls it back together?',
    '噪声让墨滴散开，什么能把它聚回来？',
  ),
  baseline: t(
    'Add a little noise to a cloud of points repeatedly. To run the movie backwards, reversing the deterministic motion alone leaves the random spreading intact. A learned arrow at each location points toward higher probability density at the current noise level.',
    '给一团点不断加一点噪声。要把这段影片倒放，只反转确定性的运动，随机扩散却还在继续。模型在各位置学出一支箭头，指向当前噪声水平下概率密度升高的方向。',
  ),
  mechanism: t(
    'For forward drift f and a scalar diffusion coefficient g depending only on time, the score s is the spatial gradient of log density. In the reverse stochastic differential equation, integrate from late to early times. The Brownian increment has variance equal to the absolute time step per coordinate. The deterministic probability flow uses half the correction and no random term.',
    '设正向漂移为 f，标量扩散系数 g 只依赖时间。分数 s 是对数密度对空间坐标的梯度。反向随机微分方程从晚到早积分，布朗增量每一维的方差等于时间步长的绝对值。确定性的概率流只取一半修正项，并去掉随机项。',
  ),
  formula: String.raw`\begin{aligned}s_t(x)&=\nabla_x\log p_t(x)\\dx&=[f-g^2s_t]\,dt+g\,d\bar W,\quad dt<0\\\frac{dx_{\rm flow}}{dt}&=f-\tfrac12g^2s_t\end{aligned}`,
  walk: t(
    'At a snapshot with density N(0,4), x = 2 gives score −0.5. Set f = 0 and g = 2. The reverse drift is +2. Multiply by −0.1 and the conditional mean moves left to 1.8. The flow takes a smaller Euler step to 1.9.',
    '在密度为 N(0,4) 的时刻，x = 2 处的分数为 −0.5。取 f = 0、g = 2，反向漂移为 +2。乘以 −0.1，条件均值向左移到 1.8。概率流的欧拉步更小，走到 1.9。',
  ),
  experiment: t(
    'Table 1 reports CIFAR-10 Fréchet Inception Distance (FID) over five sampling runs. Look at the variance-exploding process with the SMLD model. A predictor crosses to the next time level. A Langevin corrector takes a noisy score step at a given level. Compare equal numbers of score evaluations.',
    '表 1 报告 CIFAR-10 上五轮采样的弗雷歇 Inception 距离（FID）。看方差爆炸过程搭配 SMLD 模型的一栏。预测步跨到下一个时刻，朗之万校正步在给定时刻沿分数方向带噪移动。比较时对齐分数网络的调用次数。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How should we spend 2,000 score calls?', '2,000 次分数计算怎么分配？'),
    metric: t('CIFAR-10 FID', 'CIFAR-10 的 FID'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('2,000 predictions', '预测 2,000 次'), 4.74],
      [t('2,000 corrections', '校正 2,000 次'), 20.43],
      [t('1,000 pairs', '预测校正各 1,000 次'), 3.6],
    ],
    pair: [0, 2],
    at: t('Table 1, VE / SMLD, reverse diffusion row, means', '表 1，VE / SMLD 的反向扩散行，均值'),
  },
  interpretation: t(
    'Pairing the steps lowers mean FID by 1.14 versus prediction alone at this budget. With 1,000 predictor calls alone it is 4.79. Comparing only against 4.79 would also change the budget.',
    '预算相同时，搭配两步比只预测的平均 FID 低 1.14。若只预测 1,000 次，FID 是 4.79。只拿 4.79 作对照也会改变预算。',
  ),
  caveat: t(
    'With an exact score and continuous integration the flow shares the time marginals of the stochastic process. Individual paths still differ. Numerical error and score error both affect samples.',
    '分数精确且连续积分时，概率流与随机过程在各时刻的边缘分布相同。单条轨迹仍会不同。数值误差和分数估计误差都会影响样本。',
  ),
  next: {
    title: 'Denoising Diffusion Implicit Models',
    url: 'https://arxiv.org/pdf/2010.02502v4',
    guide: 'denoising-diffusion-implicit-models',
    where: t(
      'DDIM, Equation 12 and the time subsequence on p. 5',
      'DDIM 第 5 页公式 12 与时间子序列',
    ),
    lesson: t(
      'Set the fresh noise coefficient in DDIM to zero and compare a finite jump with the flow equation. Both allow deterministic sampling from random initial conditions. Step size still matters.',
      '将 DDIM 新增噪声系数设为零，把有限跳步与概率流方程对照。两者都能从随机初值出发确定性采样，步长依然重要。',
    ),
  },
  checks: [
    [
      t('Why does a positive drift move the point left here?', '这里的正漂移为什么让点向左走？'),
      t(
        'Reverse integration uses a negative time increment. Changing the drift sign again would move the mean away from the center.',
        '反向积分的时间增量为负。再把漂移反号反而会让均值远离中心。',
      ),
    ],
    [
      t(
        'Does halving the stochastic drift correction alone recover the flow?',
        '只把随机方程的漂移修正减半就能得到概率流吗？',
      ),
      t(
        'No. The flow also removes the Brownian term. Retaining it would keep adding variance.',
        '不能。概率流还去掉了布朗项。留下它就会继续增加方差。',
      ),
    ],
  ],
  locations: t(
    'Equations 6 and 13 on pp. 4 and 7. Table 1 and the predictor–corrector comparison on p. 6.',
    '第 4、7 页公式 6 和 13，第 6 页表 1 与预测校正比较。',
  ),
  model: trace(
    'experiment',
    t('Which way does the conditional mean move?', '条件均值往哪边走？'),
    t('Current position', '当前位置'),
    t(
      'One reverse Euler step for N(0,4) at this instant, with f = 0, g = 2 and Δt = −0.1. Average over the fresh random increment.',
      '当前为 N(0,4)，取 f = 0、g = 2、Δt = −0.1，做一次反向欧拉步。对新抽取的随机增量求平均。',
    ),
    6,
    [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0],
    { label: t('Score', '分数'), tex: String.raw`-@x/4`, compute: (x) => -x / 4 },
    {
      label: t('Reverse drift', '反向漂移'),
      tex: String.raw`-4\cdot @a`,
      compute: (_x, a) => -4 * a,
    },
    {
      label: t('Mean after step', '更新后均值'),
      tex: String.raw`@x-0.1\cdot @b`,
      compute: (x, _a, b) => x - 0.1 * b,
    },
  ),
} satisfies Review;
