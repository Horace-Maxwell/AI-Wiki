import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'training-language-models-follow-instructions',
  edition: 'arXiv 2203.02155v1',
  question: t(
    'Why can a better answer earn a smaller training bonus?',
    '回答更受欢迎，训练奖励却可能更小吗？',
  ),
  baseline: t(
    'Predicting likely internet text and satisfying a request are different objectives. A human can often choose between two drafts faster than writing a replacement. InstructGPT uses both demonstrations and comparisons, then constrains how far the policy moves.',
    '预测网上常见的文本和满足一次请求是两种目标。人往往能很快选出两份草稿中较好的一份，却未必能马上重写。InstructGPT 既用示范也用比较，还约束策略偏离原模型的程度。',
  ),
  mechanism: t(
    'First learn a supervised policy from demonstrations. Fit a scalar reward r from ranked pairs by treating the difference in rewards as log odds of preference. Then sample an answer y for prompt x and optimize the policy with PPO. The sampled token log ratios against the supervised policy sum to a sequence log ratio. Their expectation under the new policy is a KL divergence.',
    '先用示范训练监督策略。再把回答对的奖励差看成偏好的对数赔率，从排序中拟合标量奖励 r。对提示 x 采样回答 y，用 PPO 优化策略。各词元相对监督策略的对数概率比相加就是整段的对数比。在新策略下取期望，便是 KL 散度。',
  ),
  formula: String.raw`\begin{aligned}P(w\succ l)&=\sigma(r_w-r_l)\\R&=r(x,y)-\beta\log\frac{\pi(y\mid x)}{\pi_0(y\mid x)}\end{aligned}`,
  walk: t(
    'If the policy makes a particular sequence four times as likely as the reference, its log ratio is about 1.386. At β = 0.2 that costs 0.277. Reward 1 becomes 0.723. A competing answer scoring 0.8 with ratio 1 now wins. These numbers illustrate the shaped reward before the PPO update.',
    '某个序列在新策略下的概率是参考策略的四倍，对数比约 1.386。β = 0.2 时扣去 0.277，奖励 1 变为 0.723。若另一回答得 0.8，概率比为 1，反而胜出。这里演示 PPO 更新前的奖励构造。',
  ),
  experiment: t(
    'Human evaluators compared outputs on held-out prompts from the API distribution. With 175 billion parameters, InstructGPT was preferred 85 ± 3% of the time to GPT-3 and 71 ± 4% to few-shot GPT-3. The study also tested a 1.3-billion-parameter model. The PPO-ptx variant mixed in gradients on pretraining data to address regressions.',
    '评审者在 API 分布的留出提示上比较输出。1,750 亿参数的 InstructGPT 对 GPT-3 的获选率为 85 ± 3%，对少样本 GPT-3 为 71 ± 4%。研究还测了 13 亿参数的模型。PPO-ptx 另混入预训练数据梯度以缓解能力回退。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How much does the opponent matter?', '换个对手，胜率变多少？'),
    metric: t('InstructGPT preference rate', 'InstructGPT 获选率'),
    unit: '%',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('vs GPT-3', '对 GPT-3'), 85.0],
      [t('vs few-shot GPT-3', '对少样本 GPT-3'), 71.0],
    ],
    pair: [0, 1],
    at: t(
      'Page 11, direct 175B comparisons, central estimates',
      '第 11 页，1,750 亿参数直接比较的中心估计',
    ),
  },
  interpretation: t(
    'The 14-point difference changes the comparator. It is not a drop measured after a second training run. The quoted uncertainty belongs to each estimate. A paired interval on the gap needs additional information.',
    '14 个百分点的差来自换对手，不能解释成再训练一次后的下降。原误差范围分别属于两项估计。要算配对差值区间还需要更多信息。',
  ),
  caveat: t(
    'The preference model approximates a particular group’s judgments. Optimizing it can exploit errors in that approximation. The KL term discourages large departures but cannot guarantee truthfulness.',
    '偏好模型近似特定评审群体的判断。优化它时可能利用这种近似中的错误。KL 项能抑制过度偏离，却不能保证真实。',
  ),
  next: {
    title: 'Constitutional AI: Harmlessness from AI Feedback',
    url: 'https://arxiv.org/pdf/2212.08073v1',
    guide: 'constitutional-ai',
    where: t('Constitutional AI, Sections 4.1–4.3', '宪法式 AI 第 4.1–4.3 节'),
    lesson: t(
      'The later study separates human feedback about helpfulness from principle-guided model comparisons about harmlessness. Ask who supplied each target before comparing rewards.',
      '后续研究把人类对有用性的反馈和模型依原则给出的无害性判断分开。比较奖励前，先看每类目标是谁给的。',
    ),
  },
  checks: [
    [
      t('What if both reward scores increase by 5?', '两个奖励都加 5 会怎样？'),
      t(
        'Their difference stays fixed, so the modeled pair preference stays fixed. Absolute reward levels are not identified by this comparison.',
        '差不变，模型给出的成对偏好也不变。单靠这种比较无法确定奖励的绝对水平。',
      ),
    ],
    [
      t('Can a sampled log ratio be negative?', '采样到的对数比能为负吗？'),
      t(
        'Yes, if the sequence became less likely. Nonnegativity applies to the expectation that defines KL.',
        '能，条件是这条序列的概率变小。非负性针对定义 KL 的期望。',
      ),
    ],
  ],
  locations: t(
    'Pages 8–9 on reward and policy training. Pages 10–11 on API evaluation and direct comparisons.',
    '第 8–9 页的奖励与策略训练，第 10–11 页的 API 评估与直接比较。',
  ),
  model: trace(
    'experiment',
    t('How strongly should the policy follow the reference?', '策略该贴近参考模型到什么程度？'),
    t('Penalty β', '惩罚系数 β'),
    t(
      'Hold the raw score at 1 and the sequence probability ratio at 4. Vary the penalty coefficient. This is a single sampled sequence.',
      '固定原始分数为 1，序列概率比为 4。调节惩罚系数。这里只算一条采样序列。',
    ),
    4,
    [0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8, 1.0],
    { label: t('Log ratio', '对数比'), tex: String.raw`\ln 4`, compute: (_x) => Math.log(4) },
    { label: t('Penalty', '扣分'), tex: String.raw`@x\cdot @a`, compute: (x, a) => x * a },
    {
      label: t('Shaped reward', '调整后奖励'),
      tex: String.raw`1-@b`,
      compute: (_x, _a, b) => 1 - b,
    },
  ),
} satisfies Review;
