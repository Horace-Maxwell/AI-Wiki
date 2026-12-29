import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'reduction-imitation-learning-structured-prediction',
  edition: 'AISTATS 2011',
  question: t(
    'Who teaches a driver to recover if the expert never drifts off course?',
    '专家从不偏离路线，谁教新手回正？',
  ),
  baseline: t(
    'An expert driver stays near the middle of the track. A learner trained only on the expert’s images can drift toward the edge. The next image may be one it has never seen. Copying a good trajectory leaves a gap exactly where a corrective decision is needed.',
    '专家驾驶时靠近赛道中间。只看专家画面受训的新手可能逐渐偏向边缘。下一幅图也许从未见过。只模仿顺利轨迹，恰好漏掉需要纠正决策的地方。',
  ),
  mechanism: t(
    'DAgger rolls out a mixture of expert π* and current learner π̂. Collect states actually visited and ask the expert to label them, even when the learner chose the original action. Aggregate the new pairs with previous data and train again. Reduce the probability β of executing expert actions. The policy’s own state distribution now matters in the loss.',
    'DAgger 混用专家 π* 和当前学习者 π̂ 产生轨迹。收集实际到达的状态，让专家为它们标注，即使原来执行的是学习者的动作。将新样本和以往数据合并，再训练。逐渐减小执行专家动作的概率 β。策略自己产生的状态分布由此进入损失。',
  ),
  formula: String.raw`\begin{aligned}\pi_i&=\beta_i\pi^*+(1-\beta_i)\hat\pi_i\\D&\leftarrow D\cup\{(s,\pi^*(s)):s\sim d_{\pi_i}\}\\\ell_i(\pi)&=\mathbb E_{s\sim d_{\pi_i}}\ell(\pi(s),\pi^*(s))\end{aligned}`,
  walk: t(
    'Suppose expert demonstrations contain 1% edge states while a novice visits them 20% of the time. A policy erring on 5% of central states and 50% of edge states looks like a 5.45% error policy in the demonstration set. On its own states the rate is 14%.',
    '假设专家示范中边缘状态占 1%，新手自己却有 20% 时间处于边缘。一个在中央错 5%、边缘错 50% 的策略，在示范集看来错误率为 5.45%。放到自身状态上则是 14%。',
  ),
  experiment: t(
    'In the racing task the authors report a policy with no falls after 15 iterations in their evaluation. Section 5.3 makes the state shift particularly clear in handwriting recognition. A greedy left-to-right classifier receives previous character decisions, so a mistaken prefix changes later inputs.',
    '赛车任务中作者报告，15 轮后评测得到不再掉出赛道的策略。第 5.3 节的手写识别尤其能看清状态变化。自左向右的贪心分类器接收先前的字符判断，前缀错误会改变后面的输入。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'What changed when training included the learner’s prefixes?',
      '训练包含学习者自己的前缀后怎样？',
    ),
    metric: t('Character accuracy', '字符准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('Supervised', '监督学习'), 83.6],
      [t('DAgger', 'DAgger'), 85.5],
    ],
    pair: [0, 1],
    at: t(
      'Section 5.3 on p. 8, greedy handwriting sequence prediction',
      '第 8 页第 5.3 节，贪心手写序列预测',
    ),
  },
  interpretation: t(
    'The increase is 1.9 percentage points. A character-level score gives partial credit for a word with one wrong letter. Whole-word accuracy cannot be inferred without knowing how mistakes are distributed.',
    '提高 1.9 个百分点。按字符计分，一个词错一个字母仍可得部分分数。若不知道错误怎样分布，就无法推出整词准确率。',
  ),
  caveat: t(
    'The reduction uses assumptions on online regret and the cost of recovering from an error. It also needs expert labels on learner-induced states. A human expert may find unusual states difficult or expensive to annotate.',
    '归约依赖在线遗憾和错误恢复代价的假设，还需要专家为学习者产生的状态标注。异常状态对人工专家而言可能难判而且昂贵。',
  ),
  next: {
    title:
      'Simple Statistical Gradient-Following Algorithms for Connectionist Reinforcement Learning',
    url: 'https://people.cs.umass.edu/~barto/courses/cs687/williams92simple.pdf',
    guide: 'simple-statistical-gradient-following-algorithms',
    where: t('REINFORCE, Theorem 2 on delayed reinforcement', 'REINFORCE 关于延迟强化的定理 2'),
    lesson: t(
      'A policy gradient can use a final reward without expert action labels. DAgger requests a local corrective action. Compare the information one episode supplies under each protocol.',
      '策略梯度可以只用终局回报，无须专家动作标签。DAgger 索取局部纠正动作。可比较两种协议下每个回合提供的信息。',
    ),
  },
  checks: [
    [
      t('If β reaches zero, does expert labeling stop?', 'β 变成零，专家就无需标注了吗？'),
      t(
        'Zero removes expert actions from the rollout mixture. The visited states can still be sent to the expert for labels.',
        '零表示执行时不再混入专家动作。到达的状态仍可交给专家标注。',
      ),
    ],
    [
      t(
        'Why keep earlier examples when adding recovery states?',
        '加入回正状态时为什么还留早期样本？',
      ),
      t(
        'The learner still needs ordinary behavior and may revisit old failures. Aggregation retains evidence from multiple policies.',
        '学习者仍需掌握普通行为，也可能再遇旧问题。汇总保留来自多种策略的证据。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 3.1, the guarantees in Section 4 and evaluations in Sections 5.1–5.3.',
    '算法 3.1、第 4 节的保证与第 5.1–5.3 节评测。',
  ),
  model: trace(
    'experiment',
    t('How expensive is visiting the edge more often?', '更常走到边缘会增加多少错误？'),
    t('Edge-state fraction', '边缘状态占比'),
    t(
      'Keep the conditional errors at 5% in the center and 50% at the edge. Vary only the fraction of edge states in the evaluation population.',
      '中央错误率固定为 5%，边缘为 50%。只改变评测总体中边缘状态的占比。',
    ),
    6,
    [0.0, 0.01, 0.025, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5],
    {
      label: t('Center contribution', '中央贡献'),
      tex: String.raw`5(1-@x)`,
      compute: (x) => 5 * (1 - x),
    },
    {
      label: t('Edge contribution', '边缘贡献'),
      tex: String.raw`50\cdot @x`,
      compute: (x, _a) => 50 * x,
    },
    {
      label: t('Expected error (%)', '期望错误率（%）'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
