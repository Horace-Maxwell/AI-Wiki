import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'neural-message-passing-quantum-chemistry',
  edition: 'ICML 2017',
  question: t(
    'How does a network learn about a whole graph from small conversations?',
    '网络只做局部交流，怎么了解整张图？',
  ),
  baseline: t(
    'Consider three stations in a line. The first station knows its own number and receives a message from the middle one. It takes another round before news from the far end can reach it. A message passing neural network (MPNN) makes this communication rule explicit and learns what each message carries.',
    '想象三个站点排成一线。首站知道自己的数值，还收到中间站的消息。再过一轮，远端的消息才到得了。消息传递神经网络（MPNN）把这种通信规则写清楚，再学习每条消息该携带什么。',
  ),
  mechanism: t(
    'For node v at round t, a function M reads its state, its neighbor’s state and edge features e. Sum the incoming vectors and use update U to revise the state. After T rounds a readout R produces one graph prediction. To ignore arbitrary node numbering, aggregate neighbors symmetrically and use a permutation-invariant readout.',
    '对第 t 轮的节点 v，函数 M 读取自身状态、邻居状态与边特征 e。将收到的向量相加，交给更新函数 U 修订状态。T 轮后读出函数 R 产生整图预测。要忽略任意节点编号，应对称汇总邻居，并采用置换不变的读出。',
  ),
  formula: String.raw`\begin{aligned}m_v^{t+1}&=\sum_{w\in N(v)}M_t(h_v^t,h_w^t,e_{vw})\\h_v^{t+1}&=U_t(h_v^t,m_v^{t+1})\\\hat y&=R(\{h_v^T:v\in G\})\end{aligned}`,
  walk: t(
    'Use initial station values (1,2,4). Let each message be its sender’s value and add the sum to the old state. Updating all stations simultaneously gives (3,7,6). In round two the first station becomes 3 + 7 = 10. The far value has now influenced it.',
    '站点初值为 (1,2,4)。每条消息直接发送本站数值，将来信之和加到旧状态。所有站同步更新得到 (3,7,6)。第二轮首站变成 3 + 7 = 10。远端的值此时已经影响首站。',
  ),
  experiment: t(
    'The paper studies graph regression on QM9. Targets are computed reference properties of small molecules. For each of 13 targets divide mean absolute error by a target-specific reference tolerance. The paper reports meeting its chemical-accuracy criterion on 11 targets. Table 2 summarizes ratios across tasks.',
    '论文研究 QM9 上的图回归。目标是小分子的计算参考性质。对 13 个目标分别用平均绝对误差除以各自的参照容差。论文报告其中 11 项满足所用的化学精度标准。表 2 汇总各任务的比率。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How large was the error relative to the reference tolerances?',
      '相对参照容差，误差有多大？',
    ),
    metric: t('Mean error-to-tolerance ratio', '平均误差容差比'),
    unit: '',
    precision: 2,
    direction: 'lower',
    rows: [
      [t('HDAD', 'HDAD'), 1.35],
      [t('enn-s2s', 'enn-s2s'), 0.68],
      [t('enn-s2s-ens5', 'enn-s2s-ens5'), 0.52],
    ],
    pair: [0, 2],
    at: t(
      'Table 2, Average row, normalized errors for 13 targets',
      '表 2，平均行，13 个目标的归一化误差',
    ),
  },
  interpretation: t(
    'The five-model ensemble reduces the average ratio from 0.68 to 0.52. Even a mean below 1 allows individual targets to miss their thresholds. Different physical units are comparable here only after normalization.',
    '五模型集成使平均比率从 0.68 降到 0.52。即使均值小于 1，仍可能有单项未达标。不同物理单位经过归一化才可在这里比较。',
  ),
  caveat: t(
    'The comparison measures agreement with computed targets on a limited graph-size distribution. It does not establish agreement with laboratory measurements or accuracy on much larger graphs. Missing long-range information can limit purely local updates.',
    '比较衡量有限图规模分布上与计算目标的一致程度，无法确定与实验室测量的一致性或更大图上的精度。纯局部更新还可能缺少长距离信息。',
  ),
  next: {
    title: 'Semi-Supervised Classification with Graph Convolutional Networks',
    url: 'https://arxiv.org/pdf/1609.02907v4',
    guide: 'semi-supervised-classification-graph-convolutional',
    where: t(
      'Graph Convolutional Networks, layerwise propagation in Section 2',
      '图卷积网络，第 2 节的逐层传播',
    ),
    lesson: t(
      'Read a normalized adjacency multiplication as one particular message rule. In the broader framework the edge and both endpoint states can participate in producing a message.',
      '将归一化邻接矩阵乘法看作一种消息规则。在更一般的框架里，边与两端状态都能参与消息生成。',
    ),
  },
  checks: [
    [
      t('Why update all nodes from the previous round?', '为什么所有节点都从上一轮状态更新？'),
      t(
        'Using a newly updated neighbor in the same round would make information travel different distances depending on the processing order.',
        '同一轮若使用刚更新的邻居，信息传递距离就可能依赖处理顺序。',
      ),
    ],
    [
      t('Does a sum preserve every detail of a neighborhood?', '求和能保留邻域的每个细节吗？'),
      t(
        'No. Scalar messages 1 and 3 sum to the same value as 2 and 2. Richer learned messages can distinguish some such collisions.',
        '不能。标量消息 1 加 3 与 2 加 2 的和相同。更丰富的学习式消息可以分开其中一些冲突。',
      ),
    ],
  ],
  locations: t(
    'Message passing and readout framework, Section 8, Table 2 on p. 8 and Section 9.',
    '消息传递与读出框架、第 8 节、第 8 页表 2 与第 9 节。',
  ),
  model: trace(
    'experiment',
    t('When does the far station affect the first?', '远端站点何时影响首站？'),
    t('Initial C', 'C 的初值'),
    t(
      'Use the chain A–B–C with initial values (1,2,x). Add incoming values to the old state at each round. There is no direct edge from C to A.',
      '使用链 A–B–C，初值为 (1,2,x)。每轮将来信值加到旧状态。C 与 A 之间没有直接边。',
    ),
    8,
    [-4.0, -3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
    { label: t('A after one round', '第一轮 A'), tex: String.raw`1+2`, compute: (_x) => 1 + 2 },
    {
      label: t('B after one round', '第一轮 B'),
      tex: String.raw`2+1+@x`,
      compute: (x, _a) => 2 + 1 + x,
    },
    {
      label: t('A after two rounds', '第二轮 A'),
      tex: String.raw`@a+@b`,
      compute: (_x, a, b) => a + b,
    },
  ),
} satisfies Review;
