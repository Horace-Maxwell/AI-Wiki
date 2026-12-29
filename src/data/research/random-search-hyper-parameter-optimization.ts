import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'random-search-hyper-parameter-optimization',
  edition: 'JMLR 2012',
  question: t(
    'How can a careful grid try nine runs but only three learning rates?',
    '认真跑了九次网格搜索，怎么只试到三个学习率？',
  ),
  baseline: t(
    'Spend nine training runs on a three-by-three grid of learning rate and dropout. If performance mostly depends on learning rate, six runs repeat a choice on the important axis. Nine independent continuous draws usually explore nine different rates. The catch is deciding where to draw them.',
    '把九次训练分给学习率和随机失活率构成的三乘三网格。如果性能主要取决于学习率，六次就在重要轴上重复了选择。连续独立抽样九次通常能探索九个不同学习率。难点在于从哪里抽。',
  ),
  mechanism: t(
    'Choose a distribution over valid configurations before seeing results. Suppose the region satisfying a target has probability mass q under that distribution. For B independent trials the chance of never hitting it is the product of B misses. The complement gives the success probability. For a desired confidence c, solve the inequality by taking logs.',
    '看结果之前，先选定有效配置上的分布。假设达标区域在该分布下的概率质量为 q。独立做 B 次，全部错过的概率是 B 次未命中概率的乘积。取补集得到成功概率。给定想要的置信度 c，可取对数解不等式。',
  ),
  formula: String.raw`\begin{aligned}P(\text{hit by }B)&=1-(1-q)^B\\B_{\rm min}&=\left\lceil\frac{\log(1-c)}{\log(1-q)}\right\rceil,\quad 0<q,c<1\end{aligned}`,
  walk: t(
    'With q = 0.1, eight trials give about 56.95% chance of at least one hit. To reach 95% you need 29 independent trials. A log-uniform learning-rate distribution assigns equal mass to equal multiplicative ranges, so changing from uniform sampling can change q dramatically.',
    'q = 0.1 时，八次至少命中一次的概率约 56.95%。达到 95% 需要 29 次独立试验。对数均匀学习率分布给等倍数区间相同质量，因此从均匀抽样改过来，q 可能大变。',
  ),
  experiment: t(
    'Figure 5 covers single-hidden-layer neural networks on eight datasets. The no-preprocessing subset includes 71 of 256 jobs. The authors find eight random trials competitive with the earlier grid there. In the enlarged space including preprocessing they report needing 32 trials to outperform the grid consistently.',
    '图 5 涵盖八个数据集上的单隐层神经网络。不做预处理的子集占 256 个任务中的 71 个。作者发现在该子集随机试八次便能与早期网格竞争。扩大到包含预处理的空间后，报告需要 32 次才稳定超过网格。',
  ),
  comparison: {
    kind: 'example',
    title: t('What does doubling the trial budget buy?', '试验预算翻倍带来什么？'),
    metric: t('Probability of at least one hit', '至少一次命中的概率'),
    unit: '%',
    precision: 2,
    direction: 'higher',
    rows: [
      [t('1 trial', '1 次'), 10.0],
      [t('4 trials', '4 次'), 34.39],
      [t('8 trials', '8 次'), 56.95],
      [t('16 trials', '16 次'), 81.47],
      [t('32 trials', '32 次'), 96.57],
    ],
    pair: [0, 4],
    at: t(
      'Independent draws with fixed target mass 0.1. These are calculated chances, separate from Figure 5.',
      '固定目标质量 0.1 的独立抽样，是计算出的概率，与图 5 评测分开。',
    ),
  },
  interpretation: t(
    'Going from 8 to 16 trials gains about 24.52 percentage points. Doubling again gains about 15.10. A target occupying a smaller part of the chosen distribution would need more draws.',
    '从 8 到 16 次约增加 24.52 个百分点。再翻倍增加约 15.10 个点。若目标占所选分布的比例更小，就得抽更多次。',
  ),
  caveat: t(
    'Trials can have unequal training costs. Repeatedly selecting on one validation set also risks overfitting it. Keep a final test set untouched and report total compute, unsuccessful runs and the search distribution.',
    '每次训练成本可能不同。反复按同一验证集筛选也可能对它过拟合。应保留未触碰的最终测试集，报告总计算量、未成功的运行和搜索分布。',
  ),
  next: {
    title: 'Model-Agnostic Meta-Learning for Fast Adaptation of Deep Networks',
    url: 'https://arxiv.org/pdf/1703.03400v3',
    guide: 'model-agnostic-meta-learning-fast',
    where: t('MAML, Algorithm 1 on task-specific adaptation', 'MAML，算法 1 的任务适应'),
    lesson: t(
      'A search chooses a configuration using validation evidence. Meta-learning can instead learn a starting point across tasks. Compare what knowledge from previous trials or tasks is carried forward.',
      '搜索用验证证据挑配置。元学习可以跨任务学起点。可以对照两种方法各保留哪些先前试验或任务的信息。',
    ),
  },
  checks: [
    [
      t(
        'Can more trials find a good setting excluded from the search range?',
        '搜索范围排除了好设置，多试有用吗？',
      ),
      t(
        'If that region has mass zero, every draw misses it. The search space itself needs revision.',
        '若该区域概率质量为零，每次都错过。需要修改搜索空间本身。',
      ),
    ],
    [
      t(
        'Why not use the independent formula directly for a grid?',
        '为什么不能把独立公式直接用于网格？',
      ),
      t(
        'Grid positions are chosen together. Once the grid is fixed, its coverage is deterministic. The product of independent miss probabilities is unjustified.',
        '网格位置联合选取。固定网格之后覆盖就确定了。将独立未命中概率相乘缺乏依据。',
      ),
    ],
  ],
  locations: t(
    'Section 2.4, Figures 5–6, Figure 9 and the limitations in Section 5.',
    '第 2.4 节、图 5–6、图 9 与第 5 节的局限。',
  ),
  model: trace(
    'experiment',
    t('How many trials buy 95% confidence?', '多少次才有 95% 把握？'),
    t('Good region mass q', '好区域质量 q'),
    t(
      'Hold the desired chance of a hit at 0.95 and vary the assumed mass of the good region. Each trial is independent with the same success chance.',
      '目标命中概率固定为 0.95，改变假定的好区域质量。各次试验相互独立，成功概率相同。',
    ),
    5,
    [0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5],
    {
      label: t('Log miss chance', '未命中对数概率'),
      tex: String.raw`\ln(1-@x)`,
      compute: (x) => Math.log(1 - x),
    },
    {
      label: t('Continuous budget', '连续预算'),
      tex: String.raw`\frac{\ln(0.05)}{@a}`,
      compute: (_x, a) => Math.log(0.05) / a,
    },
    {
      label: t('Minimum trials', '最少次数'),
      tex: String.raw`\lceil @b\rceil`,
      compute: (_x, _a, b) => Math.ceil(b),
    },
  ),
} satisfies Review;
