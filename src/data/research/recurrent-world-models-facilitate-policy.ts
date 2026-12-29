import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'recurrent-world-models-facilitate-policy',
  edition: 'NeurIPS 2018',
  question: t(
    'Why can a controller win in its imagined world and fail in the original game?',
    '为什么控制器能在想象世界获胜，回到原游戏却失败？',
  ),
  baseline: t(
    'Imagine practicing a dodging game in a simulator that rarely generates danger. A controller can win there by learning the simulator’s blind spots. A learned world model is useful only to the extent that training in it produces behavior that survives contact with the original environment.',
    '设想在很少产生危险的模拟器里练习躲避。控制器学会利用模拟器的盲点就可能获胜。学得的世界模型是否有用，要看在其中训练的行为回到原环境能否奏效。',
  ),
  mechanism: t(
    'A visual encoder compresses frames to latent vectors z. A recurrent model M updates memory h using the code and action a and predicts a mixture of possible next codes. A small controller C reads the current code and memory. Temperature can alter the randomness of simulated futures. The formulas show the transition mixture, with mixture weights π summing to one.',
    '视觉编码器将画面压成潜向量 z。循环模型 M 根据编码与动作 a 更新记忆 h，预测下一个编码的混合分布。小控制器 C 读取当前编码与记忆。温度可以改变模拟未来的随机性。公式展示转移混合分布，权重 π 之和为一。',
  ),
  formula: String.raw`\begin{aligned}a_t&=C(z_t,h_t),\quad h_{t+1}=M(h_t,z_t,a_t)\\p(z_{t+1}\mid h_{t+1})&=\sum_j\pi_j\mathcal N(\mu_j,\Sigma_j)\\\mathbb E[z_{t+1}\mid h_{t+1}]&=\sum_j\pi_j\mu_j\end{aligned}`,
  walk: t(
    'Suppose the next scalar code is centered at −2 with probability 0.25 and at 2 otherwise. Its mean is 1. If each component is very narrow, samples near 1 may be rare. A mixture can preserve two plausible futures even when the average looks like neither.',
    '假设下一标量编码有 0.25 概率以 −2 为中心，其余以 2 为中心。均值为 1。若各分量很窄，接近 1 的样本反而少见。混合分布能保留两种合理未来，即使均值两边都不像。',
  ),
  experiment: t(
    'Table 1’s car racing experiment reports 632 ± 251 with visual code alone and 906 ± 21 with memory over 100 trials. That controller trained in the game. Table 2 instead trains the avoidance controller inside the learned environment and evaluates it back in the original game.',
    '表 1 的赛车实验在 100 次试验中只用视觉编码得 632 ± 251，加入记忆后为 906 ± 21。这个控制器在游戏中训练。表 2 则把躲避控制器放进学得的环境训练，再放回原游戏评测。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Which simulated temperature transferred best?', '哪种模拟温度迁移得最好？'),
    metric: t('Mean steps in the original environment', '原环境平均步数'),
    unit: '',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('τ = 0.10', 'τ = 0.10'), 193.0],
      [t('τ = 0.50', 'τ = 0.50'), 196.0],
      [t('τ = 1.00', 'τ = 1.00'), 868.0],
      [t('τ = 1.15', 'τ = 1.15'), 1092.0],
      [t('τ = 1.30', 'τ = 1.30'), 753.0],
    ],
    pair: [0, 4],
    at: t(
      'Table 2, DoomTakeCover-v0, actual score column, means only',
      '表 2，DoomTakeCover-v0，实际环境得分列，只取均值',
    ),
  },
  interpretation: t(
    'At τ = 0.10 the virtual score is 2,086 but the transferred score is 193. At 1.15 it is 918 virtually and 1,092 in the original, with reported spread ±556. Higher simulated performance would have picked the weaker transfer.',
    'τ = 0.10 时虚拟分数为 2,086，迁移后只有 193。取 1.15 时虚拟得 918，原环境得 1,092，报告波动为 ±556。若只追求模拟高分，反而会选迁移较差的方案。',
  ),
  caveat: t(
    'The learned dynamics inherit gaps in the data collected under random play. Testing many temperatures against the original environment can also influence selection. Keep a separate final evaluation and inspect failure modes.',
    '学习到的动力学继承随机游玩数据中的空白。在原环境测试多个温度也会影响选择。应保留独立最终评测，观察失败模式。',
  ),
  next: {
    title: 'Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model',
    url: 'https://arxiv.org/pdf/1911.08265v2',
    guide: 'mastering-atari-go-chess-shogi',
    where: t(
      'MuZero, the representation, dynamics and prediction functions',
      'MuZero，表示、动力学与预测函数',
    ),
    lesson: t(
      'The world model predicts a distribution of future visual codes. MuZero can learn a hidden state useful for reward, value and policy predictions without reconstructing the next frame. Compare what a planning error looks like in each setup.',
      '世界模型预测未来视觉编码的分布。MuZero 可以不重建下一帧，只学习对奖励、价值与策略预测有用的隐状态。可比较两者的规划误差如何表现。',
    ),
  },
  checks: [
    [
      t(
        'Is the mixture mean necessarily the most likely next code?',
        '混合均值一定是最可能的下一编码吗？',
      ),
      t(
        'No. It can lie between two high-density regions. A point estimate can discard the uncertainty that matters for control.',
        '不一定。它可以位于两个高密度区域之间。点估计可能丢掉对控制关键的不确定性。',
      ),
    ],
    [
      t(
        'Does more simulated randomness always improve transfer?',
        '模拟随机性越大，迁移就越好吗？',
      ),
      t(
        'The reported mean falls from 1,092 to 753 between temperatures 1.15 and 1.30. These trials show no monotone improvement.',
        '温度从 1.15 升到 1.30，报告均值从 1,092 降到 753。这些试验没有显示单调改善。',
      ),
    ],
  ],
  locations: t(
    'Model components in Section 2, Tables 1–2 on p. 4 and the temperature discussion in Section 4.2.',
    '第 2 节模型组件、第 4 页表 1–2 与第 4.2 节温度讨论。',
  ),
  model: trace(
    'experiment',
    t('Where is the average of two possible futures?', '两种可能未来的平均位置在哪里？'),
    t('Mixing temperature', '混合温度'),
    t(
      'Fix component means at −2 and 2. Set the second logit one above the first and change only the mixing temperature. Component variances stay fixed in this illustration.',
      '分量均值固定为 −2 与 2。第二项分数比第一项高一，只改变混合温度。这个例子保持分量方差不变。',
    ),
    5,
    [0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.15, 1.3, 1.5, 2.0, 3.0, 4.0],
    { label: t('Scaled gap', '缩放分差'), tex: String.raw`1/@x`, compute: (x) => 1 / x },
    {
      label: t('Positive mass', '正侧质量'),
      tex: String.raw`\frac1{1+e^{-@a}}`,
      compute: (_x, a) => 1 / (1 + Math.exp(-a)),
    },
    {
      label: t('Mean code', '均值编码'),
      tex: String.raw`4\cdot @b-2`,
      compute: (_x, _a, b) => 4 * b - 2,
    },
  ),
} satisfies Review;
