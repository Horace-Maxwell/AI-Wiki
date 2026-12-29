import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'deep-reinforcement-learning-human-preferences',
  edition: 'NeurIPS 2017 · arXiv 1706.03741v1',
  question: t(
    'What can you teach a robot by picking the better of two short clips?',
    '只挑两段短片里更好的一段，能教会机器人什么？',
  ),
  baseline: t(
    'It may be easy to tell which simulated hop looks more controlled and hard to specify a numerical reward for every instant. This paper separates the judgments a person can give from the dense reward signal a reinforcement learner uses to improve its policy.',
    '判断仿真跳跃哪一段更稳可能很容易，给每个瞬间规定数值奖励却很难。论文将人能给的判断与强化学习器用来改进策略的稠密奖励信号分开。',
  ),
  mechanism: t(
    'A learned reward model scores each observation–action pair. Add its scores along a short segment to get R. In the basic preference model, the probability of choosing A is a sigmoid of the difference between the two sums. Fit this model by cross-entropy to comparison labels q. Optimize a policy using its estimated rewards and request new comparisons as the policy changes.',
    '学习到的奖励模型给每个观测动作对打分。把短片内分数相加得到 R。基本偏好模型用两段总分之差的 sigmoid 表示选择 A 的概率。用比较标签 q 的交叉熵训练奖励模型。策略用估计奖励优化，并随行为改变继续请求比较。',
  ),
  formula: String.raw`\begin{aligned}R_\theta(A)&=\sum_{t\in A}\hat r_\theta(o_t,a_t)\\p&=\frac{e^{R_\theta(A)}}{e^{R_\theta(A)}+e^{R_\theta(B)}}\\L&=-q\log p-(1-q)\log(1-p)\end{aligned}`,
  walk: t(
    'Let A score 0.2, 0.5 and 0.3 over three frames and B total 0. The gap is 1. The model assigns A probability about 0.731. If a person chooses A, the idealized loss is about 0.313. That single vote does not specify which frame deserved credit.',
    'A 的三帧分数为 0.2、0.5、0.3，B 的总分为 0。分差为 1。模型给 A 的概率约 0.731。如果人选 A，理想化损失约为 0.313。这一票没有指定哪帧该得分。',
  ),
  experiment: t(
    'Figure 2 covers eight simulated robot tasks. The authors report that 700 human queries approach the performance of learning from the task reward. The caption distinguishes a single real-feedback run from averages of five for other curves. The separate repeated-backflip demonstration uses 900 queries in under an hour.',
    '图 2 涵盖八个仿真机器人任务。作者报告用 700 次人工查询可接近直接按任务奖励学习的表现。图注明确区分了真实反馈的一次运行和其他曲线的五次平均。另一个连续后空翻演示用了 900 次查询，耗时不到一小时。',
  ),
  comparison: {
    kind: 'example',
    title: t('How decisive is a one-point score advantage?', '高一分意味着多大偏好？'),
    metric: t('Idealized probability of choosing A', '理想化选择 A 的概率'),
    unit: '%',
    precision: 2,
    direction: 'neutral',
    rows: [
      [t('Gap −2', '差 −2'), 11.92],
      [t('Gap −1', '差 −1'), 26.89],
      [t('Tie', '平手'), 50.0],
      [t('Gap +1', '差 +1'), 73.11],
      [t('Gap +2', '差 +2'), 88.08],
    ],
    pair: [0, 4],
    at: t(
      'Basic two-way preference likelihood, without an extra random-response term',
      '基本二选一偏好似然，不含额外随机回答项',
    ),
  },
  interpretation: t(
    'A gap of 2 gives about 88% in this model. That is a model probability. It does not mean 88% of the paper’s raters voted for a particular clip. The experiments also account for noisy responses.',
    '在本模型中分差 2 对应约 88%。这是模型概率，不能说论文中 88% 的评审投给了某段短片。实验还考虑了回答噪声。',
  ),
  caveat: t(
    'An agent can discover actions that score well under the learned proxy while missing the intended behavior. Keep gathering comparisons on new behavior and reserve independent evaluations of the actual goal.',
    '智能体可能发现能在学习到的代理分数上得高分、却偏离本意的动作。应继续收集对新行为的比较，并保留针对实际目标的独立评测。',
  ),
  next: {
    title: 'Training language models to follow instructions with human feedback',
    url: 'https://arxiv.org/pdf/2203.02155v1',
    guide: 'training-language-models-follow-instructions',
    where: t(
      'InstructGPT, Figure 2 and Section 3.5 on the reward model and policy tuning',
      'InstructGPT，图 2 与第 3.5 节的奖励模型和策略调整',
    ),
    lesson: t(
      'A text completion can play the role of a short trajectory. Compare where the reward is placed and how the reference policy constrains optimization when moving from clips to responses.',
      '文本回复可以扮演短轨迹的角色。从短片换到回复时，比较奖励放在哪里、参考策略如何约束优化。',
    ),
  },
  checks: [
    [
      t(
        'What if we add one constant to every predicted per-step reward?',
        '若给每一步的预测奖励加同一常量呢？',
      ),
      t(
        'Equal-length clips gain the same total offset and their preference probability stays fixed. Unequal lengths can change the difference.',
        '等长片段增加相同总偏移，偏好概率不变。长度不同则可能改变分差。',
      ),
    ],
    [
      t(
        'Would multiplying both scores by ten also preserve the probability?',
        '将两个总分都乘十，概率也会保持吗？',
      ),
      t(
        'Their ranking survives but a nonzero gap becomes ten times larger. The predicted probability becomes more extreme.',
        '排序不变，但非零分差会扩大十倍。预测概率会更极端。',
      ),
    ],
  ],
  locations: t(
    'Preference model in Section 2, Figure 2 and Sections 3.1–3.3 including Figure 4.',
    '第 2 节偏好模型、图 2 和第 3.1–3.3 节，含图 4。',
  ),
  model: trace(
    'experiment',
    t('How surprising is a vote for A?', '投给 A 的一票有多出乎意料？'),
    t('Segment A score', '片段 A 总分'),
    t(
      'Keep B at zero and move A’s segment score. A human selects A. Use the basic model without annotator noise and compute loss in nats.',
      '固定 B 为零，改变 A 的片段总分。人选择了 A。使用不含标注噪声的基本模型，以纳特计算损失。',
    ),
    8,
    [-4.0, -3.0, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0],
    { label: t('Relative odds', '相对赔率'), tex: String.raw`e^{@x}`, compute: (x) => Math.exp(x) },
    {
      label: t('Probability of A', '选择 A 的概率'),
      tex: String.raw`\frac{@a}{1+@a}`,
      compute: (_x, a) => a / (1 + a),
    },
    {
      label: t('Loss for this vote', '该票损失'),
      tex: String.raw`-\ln(@b)`,
      compute: (_x, _a, b) => -Math.log(b),
    },
  ),
} satisfies Review;
