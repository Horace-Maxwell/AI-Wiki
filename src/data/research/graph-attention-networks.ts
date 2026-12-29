import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'graph-attention-networks',
  edition: 'ICLR 2018 · arXiv 1710.10903v3',
  question: t(
    'Should every paper cited by a paper get the same vote?',
    '一篇论文引用的所有文献，都该投同样重的一票吗？',
  ),
  baseline: t(
    'One citation may describe a central method and another may be historical context. A graph network can give every neighbor a fixed structural weight. Graph attention learns how to divide a node’s attention among its allowed neighbors using their features.',
    '一篇引文可能描述核心方法，另一篇只是交代历史背景。图网络可以按结构给邻居固定权重。图注意力根据特征学习在允许的邻居间怎样分配注意力。',
  ),
  mechanism: t(
    'Project node features h with shared matrix W. Score the concatenated projected features of destination i and source j with a learned vector a and a leaky rectifier. Softmax normalizes only over the neighborhood, including the node itself in this setup. Combine projected features using these weights. Multiple heads can learn different mixtures.',
    '用共享矩阵 W 投影节点特征 h。把接收方 i 与来源 j 的投影拼接，用学习向量 a 和带泄漏整流器打分。softmax 只在邻域内归一化，此处包括节点自身。用所得权重汇总投影特征。多个头能学出不同混合方式。',
  ),
  formula: String.raw`\begin{aligned}e_{ij}&=\operatorname{LeakyReLU}(a^\top[Wh_i\Vert Wh_j])\\\alpha_{ij}&=\frac{\exp(e_{ij})}{\sum_{k\in N_i}\exp(e_{ik})}\\h_i'&=\sigma\!\left(\sum_{j\in N_i}\alpha_{ij}Wh_j\right)\end{aligned}`,
  walk: t(
    'Give three allowed messages scalar values 1, 4 and 7 and scores 0, 0 and log 2. Their weights become 0.25, 0.25 and 0.5. The sum before activation is 4.75. Equal weights would give 4. A disconnected fourth node never enters the denominator.',
    '三个可用消息的标量值为 1、4、7，得分为 0、0、log 2。权重变为 0.25、0.25、0.5。激活前的和为 4.75。等权则为 4。没有连接的第四个节点根本不进入分母。',
  ),
  experiment: t(
    'Table 2 reports citation-network classification accuracy. GAT gives 83.0% on Cora, 72.5% on Citeseer and 79.0% on Pubmed. The corresponding GCN values are 81.5%, 70.3% and 79.0%. Table 3 evaluates a different inductive setup on unseen PPI graphs using micro-averaged F1.',
    '表 2 报告引文网络分类准确率。GAT 在 Cora 为 83.0%、Citeseer 为 72.5%、Pubmed 为 79.0%。对应 GCN 为 81.5%、70.3%、79.0%。表 3 换成归纳设置，在未见过的 PPI 图上使用微平均 F1。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How much do learned weights add over a constant attention rule?',
      '学习权重比固定注意力多带来多少？',
    ),
    metric: t('PPI micro-F1 on a 0–1 scale', 'PPI 微平均 F1，范围 0–1'),
    unit: '',
    precision: 3,
    direction: 'higher',
    rows: [
      [t('GraphSAGE*', 'GraphSAGE*'), 0.768],
      [t('Const-GAT', 'Const-GAT'), 0.934],
      [t('GAT', 'GAT'), 0.973],
    ],
    pair: [0, 2],
    at: t(
      'Table 3, PPI, central values. Const-GAT gives neighbors equal attention.',
      '表 3，PPI，取中心值。Const-GAT 给邻居等权重。',
    ),
  },
  interpretation: t(
    'GAT exceeds the constant-weight variant by 0.039. The much larger difference to GraphSAGE* also changes the design. On Pubmed the reported citation accuracy ties GCN at the displayed precision.',
    'GAT 高于等权变体 0.039。与 GraphSAGE* 的更大差距还包含设计变化。Pubmed 上按显示精度，引文分类准确率与 GCN 打平。',
  ),
  caveat: t(
    'A large coefficient describes the current weighting, without proving that a neighbor causes the label. This setup uses edges to determine eligibility but does not represent every kind of edge information. High degree increases the amount of work.',
    '大系数描述当前权重，不能证明邻居导致了标签。此设置使用边决定资格，却没有表示各种边信息。度越高，计算量也越大。',
  ),
  next: {
    title: 'Semi-Supervised Classification with Graph Convolutional Networks',
    url: 'https://arxiv.org/pdf/1609.02907v4',
    guide: 'semi-supervised-classification-graph-convolutional',
    where: t(
      'Graph Convolutional Networks, the propagation rule on p. 2',
      '图卷积网络，第 2 页传播规则',
    ),
    lesson: t(
      'Replace attention weights by a normalization based on degrees and adjacency. In both cases the graph restricts which messages can travel. Compare which data determine the mixing coefficients.',
      '将注意力权重换成基于度和邻接关系的归一化。两者都由图限制消息流向。可以比较哪些数据决定混合系数。',
    ),
  },
  checks: [
    [
      t('What if every allowed neighbor has the same logit?', '若所有可用邻居的分数相同呢？'),
      t(
        'Softmax makes the weights equal. The preactivation is the average of the projected vectors.',
        'softmax 使权重相等。激活前结果是各投影向量的平均。',
      ),
    ],
    [
      t(
        'Does one layer transmit information from a node two edges away?',
        '一层能传来隔两条边的节点信息吗？',
      ),
      t(
        'With only direct edges and self-loops, one synchronous update reaches one hop. Two successive updates can carry information across two hops.',
        '只有直接边和自环时，同步更新一次只到一跳。连续两次更新可以传两跳。',
      ),
    ],
  ],
  locations: t(
    'Section 2 attention mechanism and Section 3.4, Tables 2–3 on p. 8.',
    '第 2 节注意力机制、第 3.4 节与第 8 页表 2–3。',
  ),
  model: trace(
    'experiment',
    t(
      'What does one neighbor’s score do to the whole mixture?',
      '一个邻居的得分怎样牵动整个混合？',
    ),
    t('Third logit', '第三项分数'),
    t(
      'Three messages have values 1, 4 and 7. Hold the first two scores at zero. Vary the third after the leaky rectifier and inspect the sum before the final activation.',
      '三条消息的值是 1、4、7。前两项分数固定为零。调节第三项经过带泄漏整流后的分数，观察最后激活之前的加权和。',
    ),
    4,
    [-3.0, -2.0, -1.0, -0.5, 0.0, 0.5, 0.69314718, 1.0, 1.5, 2.0, 3.0],
    {
      label: t('Third weight before scaling', '第三项未归一权重'),
      tex: String.raw`e^{@x}`,
      compute: (x) => Math.exp(x),
    },
    { label: t('Normalizer', '归一化因子'), tex: String.raw`2+@a`, compute: (_x, a) => 2 + a },
    {
      label: t('Weighted feature', '加权特征'),
      tex: String.raw`\frac{5+7\cdot @a}{@b}`,
      compute: (_x, a, b) => (5 + 7 * a) / b,
    },
  ),
} satisfies Review;
