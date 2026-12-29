import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'causal-diagrams-empirical-research',
  edition: 'Biometrika 1995',
  question: t(
    'Does sending more reminders make people finish fewer lessons?',
    '多发提醒反而会让完课人数减少吗？',
  ),
  baseline: t(
    'A tutor sends extra reminders to learners facing a difficult assignment. Reminded learners finish less often overall. The reminder might still help within both difficulty groups. The puzzle is deciding which distribution of difficulty belongs in the comparison.',
    '老师给遇到难题的学生多发提醒。总体上，收到提醒的学生完课比例较低。可是在两种难度内部，提醒都可能有帮助。关键是比较时该使用哪种难度分布。',
  ),
  mechanism: t(
    'Draw arrows from difficulty Z to both reminder X and completion Y, and from X to Y. Under this diagram Z blocks the back-door path into X and is unaffected by X. If both actions occur at each relevant difficulty, average conditional completion rates over the same population distribution of Z. Observed groups use different weights.',
    '画出从难度 Z 指向提醒 X 和完课 Y 的箭头，再从 X 指向 Y。在这张图的假设下，Z 阻断了进入 X 的后门路径，也不受 X 影响。若每个相关难度下两种行动都出现，就按同一个总体难度分布平均条件完课率。原始观测组的权重却不同。',
  ),
  formula: String.raw`\begin{aligned}P(Y=1\mid X=x)&=\sum_z P(Y=1\mid x,z)P(z\mid x)\\P(Y=1\mid{\rm do}(X=x))&=\sum_z P(Y=1\mid x,z)P(z)\\X&\leftarrow Z\rightarrow Y,\qquad X\rightarrow Y\end{aligned}`,
  walk: t(
    'Suppose easy-task completion is 90% with a reminder and 80% without. On hard tasks it is 50% and 40%. Hard tasks make up 80% of the reminded group and 20% of the other. Observed completion is 58% versus 72%. Equal group sizes imply a population that is half hard, giving adjusted rates of 70% and 60%.',
    '假设简单任务完课率有提醒为 90%，无提醒为 80%。困难任务分别为 50% 和 40%。提醒组有 80% 是难题，另一组有 20%。观测完课率为 58% 对 72%。两组人数相同时，总体难题占一半，调整后为 70% 对 60%。',
  ),
  experiment: t(
    'Theorem 1 gives a sufficient adjustment criterion. Theorem 2 treats a different graph. A front-door mediator must intercept all directed treatment-to-outcome paths, have no unblocked back-door path from treatment to mediator, and have its back-door paths to the outcome blocked by treatment. The proofs concern identification under graph assumptions.',
    '定理 1 给出充分的调整准则。定理 2 研究另一张图。前门中介必须截断处理到结果的所有有向路径，处理与中介之间没有开放的后门路径，且中介到结果的所有后门路径都被处理阻断。证明讨论的是图假设下的可识别性。',
  ),
  comparison: {
    kind: 'example',
    title: t('What changes when difficulty is balanced?', '统一难度构成后，比较怎样翻转？'),
    metric: t('Completion rate', '完课率'),
    unit: '%',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Observed · reminder', '观测 · 提醒'), 58.0],
      [t('Observed · none', '观测 · 无提醒'), 72.0],
      [t('Adjusted · none', '调整 · 无提醒'), 60.0],
      [t('Adjusted · reminder', '调整 · 提醒'), 70.0],
    ],
    pair: [0, 3],
    at: t(
      'Teaching example with equal group sizes. Use the first pair or last pair for a treatment contrast.',
      '教学示例，两组等大。比较处理差异时看前两项或后两项。',
    ),
  },
  interpretation: t(
    'The observed difference is −14 points. Under the stated causal assumptions the adjusted difference is +10 points. Hold the action fixed across the observed and adjusted bars to see the separate effect of reweighting.',
    '观测差为 −14 个百分点。按所列因果假设，调整差为 +10 个点。固定行动比较观测和调整项，可以单独看重加权的影响。',
  ),
  caveat: t(
    'Hidden causes of reminders and completion can invalidate this diagram. Conditioning on a common effect can open a path. A formula for identification still needs adequate data, consistent interventions and a credible graph.',
    '未观测到的共同原因会让这张图失效。控制共同结果还可能打开路径。识别公式仍需充足数据、一致的干预定义与可信的图。',
  ),
  next: {
    title: '“Why Should I Trust You?”: Explaining the Predictions of Any Classifier',
    url: 'https://arxiv.org/pdf/1602.04938v3',
    guide: 'why-should-i-trust-you',
    where: t('LIME, the local surrogate objective in Section 3', 'LIME 第 3 节的局部代理目标'),
    lesson: t(
      'A model explanation describes how a prediction moves under input changes. To estimate what sending a reminder would actually do, justify which pathways can transmit or confound the effect.',
      '模型解释描述输入改变时预测如何移动。若要估计真正发提醒的作用，还得说明哪些路径会传递或混淆效应。',
    ),
  },
  checks: [
    [
      t(
        'Why avoid adjusting for a variable caused by the reminder here?',
        '这里为何避免调整提醒产生的变量？',
      ),
      t(
        'It could carry part of the effect being measured or create selection bias. It fails the stated back-door criterion’s descendant restriction.',
        '它可能传递部分待测效应，也可能造成选择偏差。它违反此处后门准则对后代变量的限制。',
      ),
    ],
    [
      t('What if no hard tasks ever receive reminders?', '如果难题从来收不到提醒呢？'),
      t(
        'The hard-task reminder rate is unsupported. The simple adjustment cannot recover it from observations alone.',
        '难题接受提醒的完课率没有数据支持。简单调整无法仅凭观测恢复它。',
      ),
    ],
  ],
  locations: t(
    'Theorems 1–2 on pp. 7–8, Corollary 1 on p. 10 and the scope discussion in Section 6.',
    '第 7–8 页定理 1–2、第 10 页推论 1 与第 6 节的适用范围讨论。',
  ),
  model: trace(
    'proof',
    t('When does the raw comparison reverse?', '原始比较何时翻转？'),
    t('Hard share with reminder', '提醒组难题占比'),
    t(
      'Fix the no-reminder group at 20% hard tasks and 72% completion. In the reminder group easy tasks finish at 90% and hard ones at 50%. Vary its mix.',
      '无提醒组固定 20% 是难题，完课率 72%。提醒组简单题完课率 90%，难题为 50%。改变提醒组构成。',
    ),
    9,
    [0.05, 0.1, 0.2, 0.3, 0.4, 0.45, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95],
    {
      label: t('Easy contribution', '简单题贡献'),
      tex: String.raw`90(1-@x)`,
      compute: (x) => 90 * (1 - x),
    },
    {
      label: t('Reminded rate (%)', '提醒组率（%）'),
      tex: String.raw`@a+50\cdot @x`,
      compute: (x, a) => a + 50 * x,
    },
    {
      label: t('Raw gap (points)', '原始差（百分点）'),
      tex: String.raw`@b-72`,
      compute: (_x, _a, b) => b - 72,
    },
  ),
} satisfies Review;
