import { t, type Review } from './review';

export default {
  id: 'proximal-policy-optimization-algorithms',
  edition: 'arXiv 1707.06347v2',
  question: t(
    'Why can a clipped policy still take a large step?',
    '已经裁剪了，策略怎么还能迈大步？',
  ),
  baseline: t(
    'A robot takes a step, sees the result and updates its policy. Collecting more experience costs time. Can it practice several times on the same batch? The further its policy moves, the less the old actions represent what it would do now.',
    '机器人迈一步，看到结果，再更新策略。收集新经验要花时间。能不能把同一批经历多练几遍？新策略变得越多，过去选的动作就越难代表它现在的行为。',
  ),
  mechanism: t(
    'For an action in the batch, r is its probability under the new policy divided by its probability under the old one. A is the estimated advantage, positive when the outcome beat expectations. PPO maximizes an average of the smaller of two terms. One uses r directly. The other clamps r to a band of width 2ε around 1.',
    '对这批数据中的一个动作，用新策略的选取概率除以旧策略的概率，得到 r。A 是估计优势，好过预期时取正。PPO 对每份样本算两项，取较小的那项，再把平均值尽量增大。一项直接用 r，另一项把 r 截到以 1 为中心、宽 2ε 的区间。',
  ),
  formula: String.raw`\ell=\min\{rA,\ \operatorname{clip}(r,1-\epsilon,1+\epsilon)A\}`,
  walk: t(
    'The old chance is 0.2, the new one 0.3. So r = 1.5. Set ε = 0.2. With A = 2 the terms are 3 and 2.4. Take 2.4. With A = −2 they become −3 and −2.4. Take −3. For a poor action the objective still penalizes the full increase in probability.',
    '旧概率 0.2，新概率 0.3，所以 r = 1.5。取 ε = 0.2。若 A = 2，两项为 3 和 2.4，取 2.4。若 A = −2，两项变成 −3 和 −2.4，取 −3。一个差动作变得更常出现时，目标仍会按全部增幅惩罚它。',
  ),
  experiment: t(
    'Each setting ran for one million time steps on each of seven continuous-control tasks, with three seeds. The authors took the mean return from the last 100 episodes of each run. On each environment they rescaled random play to 0 and the best result to 1, then averaged 21 runs.',
    '每组设置跑七项连续控制任务，每项用三个随机种子，每次运行一百万步。先取每次运行最后 100 回合的平均回报。再在每个环境内把随机策略定为 0，最好成绩定为 1，最后平均 21 次运行。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How wide should the band be?', '裁剪区间开多宽？'),
    metric: t('Mean normalized score', '平均归一化得分'),
    unit: '',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('No limit', '无限制'), -0.39],
      [t('KL 0.01', 'KL 0.01'), 0.74],
      [t('ε = 0.1', 'ε = 0.1'), 0.76],
      [t('ε = 0.2', 'ε = 0.2'), 0.82],
      [t('ε = 0.3', 'ε = 0.3'), 0.7],
    ],
    pair: [2, 3],
    at: t(
      'Table 1. No limit omits both clipping and penalty. KL uses an adaptive penalty with target 0.01. A negative score falls below the random baseline.',
      '表 1。无限制组既无裁剪也无惩罚。KL 组用目标为 0.01 的自适应惩罚。负分低于随机基线。',
    ),
  },
  interpretation: t(
    'The middle clip setting wins this comparison. HalfCheetah gives an especially bad result without clipping or a penalty, pulling down the mean. A negative aggregate does not imply that every robot did worse than random.',
    '这组比较中，中间那档裁剪得分最高。去掉裁剪和惩罚后，HalfCheetah 环境的结果尤其差，拉低了平均值。总分为负，并不能推出每个机器人都输给了随机动作。',
  ),
  caveat: t(
    'Clipping removes some incentive to keep moving in a favorable direction on this sample. Other actions share the same parameters and can still move that ratio outside the band. The method also takes repeated optimization steps. Track the actual change in the policy and evaluate on fresh episodes.',
    '裁剪让这个样本沿有利方向走得足够远后，继续前进少了动力。其他动作共用参数，仍能把这个概率比推到区间外。算法还会连续更新多次。要跟踪策略实际变了多少，并在新回合评测。',
  ),
  next: {
    title: 'Implementation Matters in Deep Policy Gradients: A Case Study on PPO and TRPO',
    url: 'https://arxiv.org/pdf/2005.12729v1',
    where: t('Engstrom et al., 2020, p. 3 and Figure 1', 'Engstrom 等，2020 年，第 3 页和图 1'),
    lesson: t(
      'The authors vary implementation choices such as value clipping, initialization and learning-rate decay. In a reproduction, record these before attributing an improvement to the policy loss.',
      '作者改动价值函数裁剪、初始化和学习率衰减等实现细节。复现时先记下这些设置，再判断提升有多少来自策略损失。',
    ),
  },
  checks: [
    [
      t(
        'Let r = 0.6, A = −2 and ε = 0.2. Which term wins?',
        'r = 0.6、A = −2、ε = 0.2 时，取哪一项？',
      ),
      t(
        'The terms are −1.2 and −1.6. The minimum is −1.6. Further reducing this bad action’s probability gives no extra benefit on this sample.',
        '两项为 −1.2 和 −1.6，取较小的 −1.6。继续降低这个差动作的概率，对这份样本已无额外收益。',
      ),
    ],
    [
      t(
        'At what ratio do you start if the policy still matches the behavior policy?',
        '当前策略与采样时完全相同，起点的比值是多少？',
      ),
      t(
        'One, wherever the sampled action has positive probability. The two terms agree and clipping initially leaves the usual policy gradient intact.',
        '只要采到的动作概率为正，比值就是一。两项相同，裁剪起初保留原来的策略梯度。',
      ),
    ],
  ],
  locations: t(
    '§3, Eqs. 6–7 and Figure 1 for the clipped term. Algorithm 1 for batch reuse. §6.1 and Table 1 for normalization and the continuous-control comparison.',
    '第 3 节式 6–7 及图 1 说明裁剪项。算法 1 说明如何复用批次。第 6.1 节和表 1 给出归一化与连续控制对照。',
  ),
} satisfies Review;
