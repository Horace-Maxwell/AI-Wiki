import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'switch-transformers',
  edition: 'JMLR 2022',
  question: t(
    'What happens to the ninth token in a queue of eight?',
    '队列只装得下八个词元，第九个怎么办？',
  ),
  baseline: t(
    'A sparse network may have room in aggregate and still turn work away. If one expert is popular, another device can sit idle while that expert fills its buffer. A batch on accelerators needs predictable array sizes.',
    '稀疏网络总容量足够，也可能有任务挤不进去。热门专家的缓冲区满了，另一台设备却闲着。加速器处理一批输入时，需要预先确定数组大小。',
  ),
  mechanism: t(
    'Switch computes router probabilities p with a softmax over N experts. It dispatches each token to the highest probability expert and scales that expert’s output by its probability. With T tokens and capacity factor c, the nominal slots per expert are cT/N. Overflow skips the expert branch but keeps the residual path. An auxiliary loss couples the fraction fᵢ routed to expert i to its average probability Pᵢ. The gradient can flow through Pᵢ.',
    'Switch 用 softmax 在 N 位专家间算出路由概率 p，只派给概率最高的一位，再用该概率缩放输出。T 个词元、容量系数 c 对应每位专家名义容量 cT/N。溢出的词元跳过专家分支，仍能沿残差通路向前。辅助损失把派给专家 i 的比例 fᵢ 与它的平均概率 Pᵢ 联系起来，梯度可以经过 Pᵢ 传回。',
  ),
  formula: String.raw`\begin{aligned}j&=\arg\max_i p_i(x)\\y&=p_j(x)E_j(x)\\L_{\rm bal}&=\alpha N\sum_i f_iP_i\end{aligned}`,
  walk: t(
    'Send 16 tokens to two experts with c = 1. If the split is 11 and 5, the first expert can process 8 and the other 5. Three skip the branch. For that split, c = 1.5 gives each expert 12 slots. Overflow vanishes but 8 of the 24 slots go unused.',
    '16 个词元分给两位专家，取 c = 1。若分成 11 和 5，前者处理 8 个，后者处理 5 个，余下 3 个跳过分支。保持分流不变，改用 c = 1.5，每人有 12 个位置。溢出消失，但 24 个位置会空出 8 个。',
  ),
  experiment: t(
    'On C4 the model predicts missing text. Table 1 uses 128 experts at alternating feedforward layers. It records throughput, quality at 100,000 steps and hours to a chosen negative log perplexity of −1.50. The chart holds the model family fixed. Figure 5 separately times a 64-expert model against T5-Base on 32 TPUv3 cores.',
    '模型在 C4 上预测缺失文本。表 1 每隔一个前馈层用 128 位专家，记录吞吐量、100,000 步后的质量和负对数困惑度达到 −1.50 所需小时。图表固定模型系列。图 5 则另用 32 个 TPUv3 核心，比较 64 位专家的模型与 T5-Base。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Does more spare room speed up Switch-Base?', '给 Switch-Base 多留空位会加速吗？'),
    metric: t('Examples per second', '每秒样本数'),
    unit: '',
    precision: 0,
    direction: 'higher',
    rows: [
      [t('c = 2.0', 'c = 2.0'), 860.0],
      [t('c = 1.25', 'c = 1.25'), 910.0],
      [t('c = 1.0', 'c = 1.0'), 1000.0],
    ],
    pair: [0, 2],
    at: t('Table 1, Switch-Base speed, excluding Base+', '表 1 的 Switch-Base 速度，不含 Base+'),
  },
  interpretation: t(
    'Reducing c from 2 to 1 raises throughput by 140 examples per second. Quality at 100,000 steps shifts from −1.554 to −1.561. Higher is better on this signed scale, so faster processing comes with a small loss here.',
    'c 从 2 降到 1，每秒多处理 140 个样本。100,000 步的分数从 −1.554 变为 −1.561。这个带符号的指标越大越好，这里处理变快，质量略降。',
  ),
  caveat: t(
    'The sevenfold timing in Figure 5 concerns time to comparable perplexity. It cannot predict response latency or stability in the largest runs. Section 8 still reports instability at scale.',
    '图 5 的七倍差距指达到相近困惑度的耗时，不能据此预测响应延迟或最大规模训练的稳定性。第 8 节仍报告了大规模训练不稳定的问题。',
  ),
  next: {
    title: 'Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer',
    url: 'https://arxiv.org/pdf/1701.06538v1',
    guide: 'outrageously-large-neural-networks',
    where: t('Equations 1 and 3–5, pp. 3–4', '第 3–4 页，公式 1 和 3–5'),
    lesson: t(
      'Compare the earlier gate that masks before softmax. Leaving one score in that normalization would give weight 1. Switch keeps the probability computed across experts, which still varies with the router.',
      '早期门控在 softmax 前遮掉落选项。若只留一项再归一化，权重恒为 1。Switch 保留全体专家一起算出的概率，路由器仍能改变它。',
    ),
  },
  checks: [
    [
      t(
        'With equal traffic to two experts and equal probabilities, what is the auxiliary loss?',
        '两位专家各分一半流量，概率也均等，辅助损失是多少？',
      ),
      t(
        'Two products of 0.5 × 0.5 sum to 0.5. Multiplication by 2α gives α.',
        '两项 0.5 × 0.5 相加为 0.5，再乘 2α，结果是 α。',
      ),
    ],
    [
      t(
        'If the first expert fills up, does the second automatically take its queue?',
        '第一位专家满了，第二位会自动接手吗？',
      ),
      t(
        'No. In this routing rule overflow bypasses the expert computation. Reassigning the token would change the algorithm.',
        '不会。这套路由让溢出词元绕过专家计算。重新派发就换了算法。',
      ),
    ],
  ],
  locations: t(
    'Figures 2, 3 and 5, Equations 3–6, Table 1 and Section 8.',
    '图 2、3、5，公式 3–6，表 1 和第 8 节。',
  ),
  model: trace(
    'system',
    t('Can an idle expert prevent overflow?', '有专家空闲，就不会溢出吗？'),
    t('Requests for A', '派给 A 的数量'),
    t(
      'Split 16 tokens between A and B. Each has exactly 8 slots. Count only tokens that reach an expert.',
      '在 A、B 之间分配 16 个词元，每位各有 8 个位置。只数真正交给专家处理的词元。',
    ),
    9,
    [0.0, 2.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 14.0, 16.0],
    {
      label: t('A processed', 'A 处理量'),
      tex: String.raw`\min(8,@x)`,
      compute: (x) => Math.min(8, x),
    },
    {
      label: t('B processed', 'B 处理量'),
      tex: String.raw`\min(8,16-@x)`,
      compute: (x, _a) => Math.min(8, 16 - x),
    },
    {
      label: t('Skipped branch', '跳过分支'),
      tex: String.raw`16-@a-@b`,
      compute: (_x, a, b) => 16 - a - b,
    },
  ),
} satisfies Review;
