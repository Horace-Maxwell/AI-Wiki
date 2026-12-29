import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'deep-learning-differential-privacy',
  edition: 'CCS 2016 · arXiv 1607.00133v2',
  fullText: 'https://arxiv.org/pdf/1607.00133v2',
  question: t(
    'Can the same training run have two different privacy bounds?',
    '同一次训练为什么会有两个不同的隐私上界？',
  ),
  baseline: t(
    'One unusually large gradient can dominate an average. A training method can limit each example’s contribution, add random noise and track how the releases accumulate. The protection claim concerns the distribution of possible outputs when one example changes. Getting a tighter bound can change what we can prove without altering the trained model.',
    '一条异常大的梯度就能主导平均值。训练时可以限制每个样本的贡献、加入随机噪声，再跟踪多次发布的累积影响。保护承诺涉及相邻数据集相差一个样本时，可能输出的分布如何改变。更紧的界能改变可证明的结论，无需改动训练出的模型。',
  ),
  mechanism: t(
    'For each sampled example clip its gradient g to Euclidean length C. Add a Gaussian vector with standard deviation σC per coordinate to the sum and divide by expected lot size L. The moments accountant bounds exponential moments of privacy loss and combines them across steps. For neighboring datasets D and D′ the inequality below must hold for every output event S.',
    '对每个抽中的样本，把梯度 g 的欧氏长度限制到 C。先求和，加入每坐标标准差为 σC 的高斯向量，再除以期望抽样数 L。矩核算法约束隐私损失的指数矩，并跨步合并。对相邻数据集 D 和 D′，下式最后一行必须对每个输出事件 S 成立。',
  ),
  formula: String.raw`\begin{aligned}\bar g_i&=g_i/\max(1,\|g_i\|_2/C)\\\tilde g&=L^{-1}\left(\sum_i\bar g_i+Z\right),\quad Z\sim\mathcal N(0,\sigma^2C^2I)\\P(M(D)\in S)&\le e^\varepsilon P(M(D')\in S)+\delta\end{aligned}`,
  walk: t(
    'With C = 2, scalar gradients 1 and 9 become 1 and 2. If the noise draw is −0.4 and L = 2, the result is 1.3. Fixing this draw makes the arithmetic repeatable. It gives no privacy guarantee for a deterministic implementation.',
    '取 C = 2，标量梯度 1 和 9 变成 1 和 2。假如这次噪声为 −0.4，L = 2，结果为 1.3。固定这次取值便于重算。确定性地照抄它并没有隐私保证。',
  ),
  experiment: t(
    'For sampling rate 0.01, σ = 4, δ = 10⁻⁵ and 10,000 steps, the paper gives ε about 1.26 with the moments accountant and 9.34 with strong composition. Both analyze the same settings. The CIFAR-10 experiments below use other settings and features pretrained using CIFAR-100 as public data.',
    '采样率 0.01、σ = 4、δ = 10⁻⁵、训练 10,000 步时，论文给出矩核算法的 ε 约为 1.26，强组合定理给出 9.34。两者分析相同设置。下图 CIFAR-10 实验另有设置，特征预训练把 CIFAR-100 当作公开数据。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How did accuracy vary across the reported budgets?',
      '不同预算下报告的准确率有何变化？',
    ),
    metric: t('CIFAR-10 test accuracy', 'CIFAR-10 测试准确率'),
    unit: '%',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('ε = 2', 'ε = 2'), 67.0],
      [t('ε = 4', 'ε = 4'), 70.0],
      [t('ε = 8', 'ε = 8'), 73.0],
    ],
    pair: [0, 2],
    at: t(
      'Figure 6 at fixed δ = 10⁻⁵, σ = 6 and clipping threshold 3',
      '图 6，固定 δ = 10⁻⁵、σ = 6、裁剪阈值 3',
    ),
  },
  interpretation: t(
    'Accuracy rises by 6 points between the endpoints. Larger ε permits a weaker guarantee at fixed δ. The first experiment also uses a lot size of 2,000 and the other two use 4,000. This comparison does not isolate ε as the only variable.',
    '两端相差 6 个百分点。固定 δ 时，较大的 ε 允许较弱的保证。第一项实验的抽样规模为 2,000，后两项为 4,000。不能把差异全部归给 ε。',
  ),
  caveat: t(
    'One person can contribute several examples. An example-level guarantee does not automatically give the same budget per person. Accounting depends on the actual sampling rule, training length and any additional releases. A clip threshold alone cannot certify privacy.',
    '一人可能贡献多个样本。样本级保证不能自动给出同等预算的个人级保证。核算取决于真实采样方式、训练长度和其他发布。仅凭裁剪阈值无法证明隐私。',
  ),
  next: {
    title: 'Communication-Efficient Learning of Deep Networks from Decentralized Data',
    url: 'https://arxiv.org/pdf/1602.05629v4',
    guide: 'communication-efficient-learning-deep-networks',
    where: t('Federated Averaging, Algorithm 1', '《联邦平均》算法 1'),
    lesson: t(
      'Federated learning changes how examples reach an aggregate. To claim a formal privacy bound, define the protected unit and analyze the full mechanism, including whatever updates are observed.',
      '联邦学习改变样本参与聚合的方式。若要声称有形式隐私界，还要定义保护单位并分析完整机制，包括可见的更新。',
    ),
  },
  checks: [
    [
      t('Why clip before averaging?', '为什么要先裁剪再平均？'),
      t(
        'Clipping the final average leaves a single large term free to control its direction. Per-example clipping explicitly limits the contribution entering the sum.',
        '只裁剪最终均值，单个大项仍可能控制方向。逐样本裁剪明确限制了进入总和的每项贡献。',
      ),
    ],
    [
      t(
        'Does a smaller reported ε always mean more noise was added?',
        '报告的 ε 更小就代表加了更多噪声吗？',
      ),
      t(
        'No. The two analyses of 10,000 steps use the same noise multiplier. A tighter analysis can certify a smaller upper bound.',
        '不一定。分析 10,000 步的两种办法用同一噪声倍数。更紧的分析能证明更小的上界。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 1, Section 3.1 including p. 4, Section 5.3 and Figure 6 on p. 9.',
    '算法 1、第 3.1 节及第 4 页、第 5.3 节与第 9 页图 6。',
  ),
  model: trace(
    'experiment',
    t('When does a larger gradient stop mattering?', '梯度增大到何时就不再有影响？'),
    t('Second gradient', '第二条梯度'),
    t(
      'Fix the first gradient at 1, the clipping norm at 2 and a single illustrative noise draw at −0.4. Inspect both signs. This displays a single noisy average, without estimating ε.',
      '第一条梯度固定为 1，裁剪范数为 2，示意噪声固定取 −0.4。比较正负两端。只展示一次含噪平均，不估计 ε。',
    ),
    10,
    [-9.0, -5.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 5.0, 9.0],
    {
      label: t('Clipped gradient', '裁剪后梯度'),
      tex: String.raw`\min(2,\max(-2,@x))`,
      compute: (x) => Math.min(2, Math.max(-2, x)),
    },
    { label: t('Clipped sum', '裁剪后求和'), tex: String.raw`1+@a`, compute: (_x, a) => 1 + a },
    {
      label: t('Noisy average', '含噪均值'),
      tex: String.raw`\frac{@b-0.4}{2}`,
      compute: (_x, _a, b) => (b - 0.4) / 2,
    },
  ),
} satisfies Review;
