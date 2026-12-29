import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'constitutional-ai',
  edition: 'arXiv 2212.08073v1',
  question: t(
    'If a model judges its own answers, where do human choices enter?',
    '让模型自己评答案，人还在哪些环节作决定？',
  ),
  baseline: t(
    'A refusal may avoid a bad outcome while abandoning a reasonable part of the request. Constitutional AI asks a model to critique drafts against written principles, then tests whether a revised response can remain helpful. Someone still chooses the principles and evaluation criteria.',
    '拒答可以避开不良后果，也可能丢下请求中合理的部分。宪法式 AI 让模型依照书面原则批评草稿，再看修改后能否继续提供帮助。原则和评估标准仍需人来定。',
  ),
  mechanism: t(
    'In the supervised phase generate a draft, request a critique and revise it. Train on the revision. In the reinforcement phase use a model’s comparison of two responses as a soft label p for harmlessness. Mix these comparisons with human judgments of helpfulness. A preference model predicts q. The binary cross-entropy below shows how a soft target can train such a predictor.',
    '监督阶段先生成草稿，再要求批评、修改，用修订稿训练。强化阶段由模型比较两个回答，给出无害性软标签 p，再混入人类对有用性的判断。偏好模型预测 q。下式的二元交叉熵展示软目标怎样训练这类预测器。',
  ),
  formula: String.raw`L=-p\log q-(1-p)\log(1-q)`,
  walk: t(
    'A model judge can be overly sure of the answer it has just explained. For one variant the authors clamp targets to the interval from 0.4 to 0.6. With p initially 0.95 and q = 0.7, the derivative with respect to the prediction logit is q − p. Clamping changes it from −0.25 to +0.10. Even the update direction reverses.',
    '模型评审可能对刚解释过的选择过度自信。有一种变体把目标限制在 0.4 到 0.6。原 p 为 0.95，q = 0.7，损失对预测对数几率的导数是 q − p。截断后导数从 −0.25 变成 +0.10，更新方向都反了。',
  ),
  experiment: t(
    'Section 4.2 lists 135,296 human helpfulness comparisons and 182,831 model-generated harmlessness comparisons. For evaluation, crowdworkers compared answers in conversations. Figure 8 tracks relative Elo by training progress, separately for helpfulness and harmlessness. Evaluators were instructed to prefer a helpful explanation over evasiveness among harmless replies.',
    '第 4.2 节列出 135,296 对人类有用性比较和 182,831 对模型生成的无害性比较。评估由众包人员在对话中比较回答。图 8 分有用性、无害性两项，跟踪相对 Elo 随训练的变化。无害回答之间，评审按要求优先选有解释、少回避的版本。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Who supplied the comparison labels?', '谁提供了比较标签？'),
    metric: t('Training comparisons', '训练比较对数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Human, helpfulness', '人评有用性'), 135296.0],
      [t('Model, harmlessness', '模型评无害性'), 182831.0],
    ],
    pair: [0, 1],
    at: t('Section 4.2, preference data counts', '第 4.2 节，偏好数据计数'),
  },
  interpretation: t(
    'There are 47,535 more model-labeled comparisons in this mixture. Counts describe supervision. Figure 8 separately reports improved harmlessness with relatively little helpfulness cost under that judging protocol.',
    '混合数据中模型标注多出 47,535 对。数量说明监督来源。图 8 另报在该评审规则下，无害性有所改善，有用性损失相对小。',
  ),
  caveat: t(
    'Elo depends on opponents and the reference point. Changing how evasive answers are judged changes the ordering pressure. Agreement with a model judge can also repeat a bias shared by both models.',
    'Elo 取决于对手和参考点。改变回避式回答的评价办法，会改变排序压力。迎合模型评审还可能重复两个模型共有的偏差。',
  ),
  next: {
    title: 'Training language models to follow instructions with human feedback',
    url: 'https://arxiv.org/pdf/2203.02155v1',
    guide: 'training-language-models-follow-instructions',
    where: t('InstructGPT, pp. 8–9 on reward modeling', 'InstructGPT 第 8–9 页的奖励建模'),
    lesson: t(
      'Compare a human-ranked pair with a probability from a model. The same preference architecture can learn from targets whose sources and uncertainty differ.',
      '把人排出的先后和模型给出的概率放在一起看。相同的偏好结构可以学习来源和不确定程度不同的目标。',
    ),
  },
  checks: [
    [
      t(
        'Does a target of 0.6 tell the generator to refuse 60% of requests?',
        '目标 0.6 是要求生成器拒绝 60% 的请求吗？',
      ),
      t(
        'No. It is a soft label for a particular pair. Neither response has to be a refusal.',
        '不是。它只标注一对具体回答，两条都可以没有拒答。',
      ),
    ],
    [
      t('What if the model judge already gives 0.55?', '若模型评审本来就给 0.55 呢？'),
      t(
        'It lies inside the interval. The target and its logit gradient stay unchanged.',
        '它在区间内。目标与对应的对数几率梯度都不变。',
      ),
    ],
  ],
  locations: t(
    'Figure 1. Pages 8, 11–12 on feedback, label calibration and Figure 8. Section 4.5 on evasiveness.',
    '图 1，第 8、11–12 页的反馈、标签校准和图 8，第 4.5 节对回避的讨论。',
  ),
  model: trace(
    'experiment',
    t('When does clipping reverse a gradient?', '截断何时会反转梯度？'),
    t('Judge probability', '评审概率'),
    t(
      'Fix the prediction at 0.7. Explore one binary comparison with the paper’s 0.4 to 0.6 clipping rule. These are illustrative derivatives.',
      '把预测固定在 0.7。用论文的 0.4 到 0.6 截断规则研究一次二选一比较。导数是教学算例。',
    ),
    9,
    [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.95, 1.0],
    { label: t('Raw gradient', '原始梯度'), tex: String.raw`0.7-@x`, compute: (x) => 0.7 - x },
    {
      label: t('Clipped target', '截断后目标'),
      tex: String.raw`\min(0.6,\max(0.4,@x))`,
      compute: (x, _a) => Math.min(0.6, Math.max(0.4, x)),
    },
    {
      label: t('Revised gradient', '新梯度'),
      tex: String.raw`0.7-@b`,
      compute: (_x, _a, b) => 0.7 - b,
    },
  ),
} satisfies Review;
