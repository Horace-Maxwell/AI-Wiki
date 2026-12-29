import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'model-agnostic-meta-learning-fast',
  edition: 'ICML 2017 · arXiv 1703.03400v3',
  fullText: 'https://arxiv.org/pdf/1703.03400v3',
  question: t(
    'Can a model learn a better place to start learning?',
    '模型能不能学到更好的学习起点？',
  ),
  baseline: t(
    'Suppose tomorrow’s task is to recognize unfamiliar characters from a single drawing each. Training a classifier for today’s alphabet may help, but it does not directly reward rapid adaptation. Model-agnostic meta-learning (MAML) grades a starting point by what happens after a small amount of practice.',
    '假设明天要认一套陌生字符，每个只给一张样图。训练今天这套字母的分类器可能有用，却没有直接奖励快速适应。模型无关元学习（MAML）根据少量练习后的表现给起点打分。',
  ),
  mechanism: t(
    'Sample a task i and split its examples into support S and query Q. Take a gradient step on S to obtain task-specific parameters θ′. Measure loss on Q and differentiate through the update to improve the common initialization θ. For one inner step with learning rate α, the derivative of the update involves the support Hessian H.',
    '抽取任务 i，将样本分成支持集 S 与查询集 Q。先在 S 上做一步梯度更新，得到任务参数 θ′。再用 Q 衡量损失，穿过更新步骤求导，改善公共初值 θ。若内层只走一步、学习率为 α，更新的导数会涉及支持集海森矩阵 H。',
  ),
  formula: String.raw`\begin{aligned}\theta_i'&=\theta-\alpha\nabla L_{S_i}(\theta)\\J(\theta)&=\sum_i L_{Q_i}(\theta_i')\\\nabla J&=\sum_i(I-\alpha H_{S_i})^\top\nabla_{\theta_i'}L_{Q_i}(\theta_i')\end{aligned}`,
  walk: t(
    'Take support loss (θ − 4)²/2 and query loss (θ′ − 5)²/2. From θ = 0 with α = 0.5 the adapted value is 2. The query derivative there is −3. Multiply by the update derivative 0.5 to obtain a meta-gradient of −1.5. A first-order approximation would use −3.',
    '支持损失取 (θ − 4)²/2，查询损失取 (θ′ − 5)²/2。从 θ = 0 出发，α = 0.5，适应后得到 2。该处查询导数为 −3。乘更新导数 0.5，元梯度为 −1.5。一阶近似会使用 −3。',
  ),
  experiment: t(
    'Table 1 reports 98.7% on five-way one-shot Omniglot. For the more difficult MiniImageNet tasks, each episode again has five candidate classes and one labeled example per class in the one-shot column. The first-order variant avoids second derivatives and the paper reports roughly 33% faster network computation.',
    '表 1 报告 Omniglot 五分类单样本准确率为 98.7%。更难的 MiniImageNet 单样本列中，每个任务同样有五个候选类，每类一个标注例子。一阶变体省去二阶导，论文报告网络计算约快 33%。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How close is the first-order approximation?', '一阶近似有多接近？'),
    metric: t('MiniImageNet one-shot accuracy', 'MiniImageNet 单样本准确率'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('Matching Nets', 'Matching Nets'), 43.56],
      [t('First-order MAML', '一阶 MAML'), 48.07],
      [t('MAML', 'MAML'), 48.7],
    ],
    pair: [0, 2],
    at: t(
      'Table 1, lower panel, five-way one-shot mean accuracy',
      '表 1 下半部分，五分类单样本平均准确率',
    ),
  },
  interpretation: t(
    'The full model leads the approximation by 0.63 points here, smaller than the reported ±1.84 and ±1.75 intervals. In the five-shot column the order even flips, 63.11% versus 63.15%. These results give little basis for a universal ranking.',
    '完整模型在此高 0.63 个百分点，小于所报区间半宽 ±1.84 和 ±1.75。五样本列顺序甚至反转，63.11% 对 63.15%。这些结果不足以推出普遍排名。',
  ),
  caveat: t(
    'Meta-training assumes a useful relationship between practice and future tasks. In the control experiments a single policy update can require 20 or 40 rollouts. One gradient step need not be a small data budget.',
    '元训练假设练习任务与未来任务有可利用的关联。控制实验中，一次策略更新可能需要 20 或 40 条轨迹。一步梯度更新的数据预算未必小。',
  ),
  next: {
    title: 'Overcoming catastrophic forgetting in neural networks',
    url: 'https://arxiv.org/pdf/1612.00796v2',
    guide: 'overcoming-catastrophic-forgetting-neural-networks',
    where: t(
      'Elastic weight consolidation, the diagonal quadratic penalty',
      '弹性权重巩固，对角二次惩罚',
    ),
    lesson: t(
      'MAML searches for parameters that can move usefully on a new task. Consolidation measures which moves might damage prior performance. Compare the roles of curvature in those updates.',
      'MAML 寻找能在新任务上有效移动的参数。巩固估计哪些移动可能破坏既有表现。可以对照曲率在两种更新中的作用。',
    ),
  },
  checks: [
    [
      t('Why keep query examples separate?', '为什么要单独留查询样本？'),
      t(
        'The outer loss should reward transfer to fresh examples after adaptation. Reusing practice examples could reward fitting them alone.',
        '外层损失应该奖励适应后迁移到新例子的能力。复用练习样本可能只奖励拟合练习本身。',
      ),
    ],
    [
      t(
        'At α = 1 in this example, why is the exact meta-gradient zero?',
        '例中 α = 1 时精确元梯度为何是零？',
      ),
      t(
        'The inner update always lands at 4 regardless of its starting point. Moving the start cannot affect that step’s query loss.',
        '不论从哪里开始，内层更新总会到 4。移动起点无法影响这一步后的查询损失。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 1, Table 1 and Section 5.2 on p. 7, Section 5.3 on control.',
    '算法 1、第 7 页表 1 和第 5.2 节，以及控制任务的第 5.3 节。',
  ),
  model: trace(
    'experiment',
    t('How does one training step change the outer gradient?', '一步训练怎样改变外层梯度？'),
    t('Inner rate α', '内层学习率 α'),
    t(
      'Start at zero. The support optimum is 4 and the query optimum 5. Both losses have curvature one. Vary the inner learning rate.',
      '从零开始。支持集最优值为 4，查询集最优值为 5。两个损失曲率都为一。调内层学习率。',
    ),
    4,
    [0.0, 0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 1.0, 1.1, 1.25, 1.5],
    { label: t('Adapted value', '适应后参数'), tex: String.raw`4\cdot @x`, compute: (x) => 4 * x },
    { label: t('Query gradient', '查询梯度'), tex: String.raw`@a-5`, compute: (_x, a) => a - 5 },
    {
      label: t('Meta-gradient', '元梯度'),
      tex: String.raw`@b(1-@x)`,
      compute: (x, _a, b) => b * (1 - x),
    },
  ),
} satisfies Review;
