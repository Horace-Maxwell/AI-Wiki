import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'lottery-ticket-hypothesis',
  edition: 'ICLR 2019 · arXiv 1803.03635v5',
  question: t(
    'Is the secret in the surviving wires or their starting values?',
    '秘密在留下的连线，还是它们的初值？',
  ),
  baseline: t(
    'Train a dense network, then remove connections whose learned weights are small. A remaining sparse network can perform well after tuning. The lottery ticket hypothesis asks a stronger question. Could that same subnetwork have learned competitively from its original start?',
    '先训练稠密网络，再剪去学到的权重较小的连接。留下的稀疏网络经过调整可能表现不错。彩票假说问得更进一步。这张子网若回到原来的起点，能否也学得一样好？',
  ),
  mechanism: t(
    'Save initial parameters θ₀. Train, use final magnitudes to update a binary mask m, reset surviving parameters to their values in θ₀ and train again. Compare with the same mask and a fresh random draw θ′. In the simplified schedule below, pruning fraction p of survivors each round multiplies the remaining count by 1 − p.',
    '保存初始参数 θ₀。先训练，用最终权重的绝对值更新二元掩码 m，将保留参数重置为 θ₀ 里的初值，再训练。对照组用同一掩码，重新随机抽取 θ′。下方简化日程中，每轮剪掉剩余连接的比例 p，余量就乘 1 − p。',
  ),
  formula: String.raw`\begin{aligned}\theta_{\rm ticket}&=m\odot\theta_0,\quad \theta_{\rm control}=m\odot\theta'\\N_r&=N_0(1-p)^r\\{\rm sparsity}_r&=1-N_r/N_0\end{aligned}`,
  walk: t(
    'Starting with 10,000 connections, prune 20% of survivors four times. The counts go through 8,000, 6,400, 5,120 and 4,096. Repeated pruning removes 59.04% overall. Removing 20% of the original total each round would leave only 2,000.',
    '从 10,000 条连接开始，每轮剪剩余的 20%，共四轮。依次剩 8,000、6,400、5,120 和 4,096。合计剪掉 59.04%。若每轮都按初始总数剪 20%，就只剩 2,000。',
  ),
  experiment: t(
    'For LeNet-300-100 on MNIST, Section 2 uses the iteration of minimum validation loss to measure learning speed. Near 21% remaining weights the ticket reaches that point 38% earlier than the original network. Against a randomly reinitialized version of the same shape the paper reports a factor of 2.51.',
    '在 MNIST 的 LeNet-300-100 上，第 2 节用达到最低验证损失的迭代位置衡量学习速度。剩约 21% 权重时，中奖彩票比原网络早 38% 达到该点。相对相同形状重新随机初始化的版本，论文报告速度比为 2.51。',
  ),
  comparison: {
    kind: 'example',
    title: t(
      'Why does repeated pruning slow down in absolute count?',
      '为什么每轮剪掉的绝对数量越来越少？',
    ),
    metric: t('Remaining connections', '剩余连接数'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Round 0', '第 0 轮'), 10000.0],
      [t('Round 1', '第 1 轮'), 8000.0],
      [t('Round 2', '第 2 轮'), 6400.0],
      [t('Round 3', '第 3 轮'), 5120.0],
      [t('Round 4', '第 4 轮'), 4096.0],
    ],
    pair: [0, 4],
    at: t(
      'Hypothetical uniform 20% pruning of survivors, no layer-specific exceptions',
      '假设所有层每轮统一剪去剩余的 20%，没有分层例外',
    ),
  },
  interpretation: t(
    'The first pass removes 2,000 and the fourth removes 1,024. The chart counts connections. It cannot predict the paper’s accuracy curve, its layer-specific schedule or the wall time of sparse kernels.',
    '第一轮剪 2,000 条，第四轮剪 1,024 条。图中只数连接，无法预测论文中的准确率曲线、逐层剪枝安排或稀疏内核运行时间。',
  ),
  caveat: t(
    'Finding the mask can require many dense or partly dense training runs. Deeper models in the study are sensitive to the initial learning schedule. Report search cost separately from training the final subnetwork.',
    '寻找掩码可能需要多次稠密或部分稠密训练。研究中较深的模型对起始学习日程敏感。应把搜索成本和最终子网训练成本分开报告。',
  ),
  next: {
    title: 'Overcoming catastrophic forgetting in neural networks',
    url: 'https://arxiv.org/pdf/1612.00796v2',
    guide: 'overcoming-catastrophic-forgetting-neural-networks',
    where: t(
      'Elastic weight consolidation, the parameter importance term in Section 2',
      '弹性权重巩固，第 2 节的参数重要性项',
    ),
    lesson: t(
      'Pruning asks which weights can be removed for a task. Consolidation asks which changes would harm an older task. Compare a magnitude ranking with a local sensitivity estimate.',
      '剪枝问某任务可去掉哪些权重。巩固问哪些变化会伤害旧任务。可以比较绝对值排序和局部敏感度估计。',
    ),
  },
  checks: [
    [
      t('Why give the fresh initialization the same mask?', '重新初始化时为什么沿用同一掩码？'),
      t(
        'Keeping the wiring fixed helps separate the effect of starting values from the effect of network shape.',
        '固定连线有助于区分初值和网络形状的影响。',
      ),
    ],
    [
      t(
        'Does reaching minimum loss earlier prove end-to-end speedup?',
        '更早达到最低损失就证明全流程加速了吗？',
      ),
      t(
        'It measures iterations on the selected subnetwork. Mask discovery, the cost per step and hardware support are additional terms.',
        '它衡量选中子网的迭代次数。找掩码、每步成本与硬件支持还要另算。',
      ),
    ],
  ],
  locations: t(
    'Section 2 on LeNet-300-100, Figures 3–4 and the reinitialization comparison on p. 4, Section 6.',
    'LeNet-300-100 的第 2 节、图 3–4 和第 4 页重新初始化对照、第 6 节。',
  ),
  model: trace(
    'experiment',
    t('How many rounds leave less than a quarter?', '几轮后剩不到四分之一？'),
    t('Rounds r', '轮数 r'),
    t(
      'Use a continuous fraction for 20% removed each round. Ignore rounding individual connections. Read the final quantity as percent removed.',
      '每轮剪 20%，按连续比例计算。忽略单条连接取整，最终读数为已剪百分比。',
    ),
    4,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0],
    {
      label: t('Retained fraction', '保留比例'),
      tex: String.raw`0.8^{@x}`,
      compute: (x) => 0.8 ** x,
    },
    { label: t('Pruned fraction', '剪去比例'), tex: String.raw`1-@a`, compute: (_x, a) => 1 - a },
    {
      label: t('Sparsity (%)', '稀疏率（%）'),
      tex: String.raw`100\cdot @b`,
      compute: (_x, _a, b) => 100 * b,
    },
  ),
} satisfies Review;
