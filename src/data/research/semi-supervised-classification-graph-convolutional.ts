import { t, type Review } from './review';

export default {
  id: 'semi-supervised-classification-graph-convolutional',
  edition: 'arXiv 1609.02907v4',
  question: t(
    'Can a paper help classify its neighbors before anyone labels it?',
    '一篇还没标注的论文，能帮助判断相邻论文的类别吗？',
  ),
  baseline: t(
    'Suppose we know which papers cite each other and which words each uses. We only know the field of a few. A text classifier sees the words. A label propagation rule can spread known answers. The graph convolutional network learns how to use features passed along the links, including features from unlabeled papers.',
    '假设我们知道论文之间的引用关系，也知道每篇用了哪些词。只有少数论文标了学科。文本分类器看词，标签传播可以沿边传递已知答案。图卷积网络学习怎样用沿边传来的特征，没标注的论文也能提供特征。',
  ),
  mechanism: t(
    'Add a self-loop to each node so it also hears itself. Let Ã be this adjacency matrix, D̃ the diagonal matrix of its row sums, H the node features, W shared trainable weights and σ an activation. Every edge is scaled using the degrees of both endpoints. On an undirected graph the weight from i to j matches the weight from j to i.',
    '给每个节点加一条自环，让它听到自己。Ã 是加环后的邻接矩阵，D̃ 是把行和放在对角线上的度矩阵，H 放节点特征，W 是共享的可训练权重，σ 为激活函数。每条边按两端的度共同缩放。无向图里，从 i 传到 j 和从 j 传到 i 的权重相同。',
  ),
  formula: String.raw`H'=\sigma\!\left(\tilde D^{-1/2}\tilde A\tilde D^{-1/2}H W\right)`,
  walk: t(
    'Take a three-node line with features [1, 0, 3], W = 1 and identity activation. After adding loops the degrees are [2, 3, 2]. The center gets 1/√6 + 0/3 + 3/√6 ≈ 1.633. A plain average would give 4/3. Even the sum of weights, 2/√6 + 1/3, differs from 1.',
    '取三个节点排成的线，特征为 [1, 0, 3]，W = 1，激活直接返回输入。加环后的度为 [2, 3, 2]。中间点收到 1/√6 + 0/3 + 3/√6 ≈ 1.633。普通平均会给 4/3。就连权重之和 2/√6 + 1/3 也不等于 1。',
  ),
  experiment: t(
    'Cora has 2,708 papers and 7 classes. Training uses 20 labels per class, with features visible for every node. Another 500 labels serve validation and 1,000 are for testing. The two-layer GCN has 16 hidden units and trains with Adam at 0.01 for up to 200 epochs, stopping early on validation loss. Its fixed-split result averages 100 initializations. Labels for fitting the loss cover only 140 nodes.',
    'Cora 有 2,708 篇论文、7 个类别。每类取 20 个标签训练，所有节点的特征都可见。另用 500 个标签验证、1,000 个测试。两层 GCN 有 16 个隐藏单元，用 Adam 以 0.01 的学习率训练，最多 200 轮，按验证损失提前停止。固定划分下的成绩平均了 100 次不同初始化。参与训练损失的只有 140 个节点。',
  ),
  comparison: {
    kind: 'reported',
    title: t('Hold the citation graph fixed', '固定这张引用图'),
    metric: t('Cora test accuracy', 'Cora 测试准确率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('DeepWalk', 'DeepWalk'), 67.2],
      [t('Label spread', '标签传播'), 68.0],
      [t('ICA', 'ICA'), 75.1],
      [t('Planetoid*', 'Planetoid*'), 75.7],
      [t('GCN', 'GCN'), 81.5],
    ],
    pair: [3, 4],
    at: t(
      'Table 2, Cora column on the standard split. The label-spread row is LP. Planetoid* is its best reported variant. Some baselines were taken from prior work.',
      '表 2，标准划分的 Cora 列。标签传播对应 LP 行。Planetoid* 取该方法所报的最好版本。部分基线引自前人。',
    ),
  },
  interpretation: t(
    'GCN leads Planetoid* by 5.8 points here. Change which nodes get labels and you change the problem. The separate average for ten random splits is 80.1%. Repeating weight initialization and redrawing the labeled nodes test different sources of variation.',
    '这组 GCN 领先 Planetoid* 5.8 个百分点。给哪些节点贴标签一变，问题也就变了。另做十次随机划分，平均为 80.1%。反复初始化权重和重抽有标签的节点，考察的是两种波动。',
  ),
  caveat: t(
    'This is transductive. Test labels stay hidden, yet the model can see test-node features and connections during training. Predicting a paper that appears next year is a different test. Mixing can also blur distinctions when neighboring papers argue against or come from different fields.',
    '这是直推式学习。测试标签藏起来了，训练时却看得到测试节点的特征和连接。预测明年才发表的论文又是另一种考验。相邻论文若观点相反或属于不同学科，混合特征还可能抹掉差异。',
  ),
  next: {
    title: 'Inductive Representation Learning on Large Graphs',
    url: 'https://arxiv.org/pdf/1706.02216v4',
    where: t('Hamilton et al., 2017, Algorithm 1 and §3', 'Hamilton 等，2017 年，算法 1 和第 3 节'),
    lesson: t(
      'GraphSAGE learns a neighborhood aggregation function and can sample neighbors. Try holding out whole nodes or graphs and compute their representations from available features at prediction time.',
      'GraphSAGE 学习邻域聚合函数，还可以抽取邻居。试着留出整个节点或整张图，预测时再根据可用特征计算它们的表示。',
    ),
  },
  checks: [
    [
      t('Can a value at one end reach the other in one layer?', '一层就能把一端的值传到另一端吗？'),
      t(
        'No. Each layer moves information at most one edge in this graph. Two layers create a route through the middle node.',
        '不能。这里一层最多走一条边。两层才有一条经过中间节点的路径。',
      ),
    ],
    [
      t('What does an isolated node receive after we add the loop?', '孤立节点加自环后收到什么？'),
      t(
        'Its degree becomes 1, so its self-weight is 1. It applies W and the activation to its own features alone.',
        '度变成 1，自身权重就是 1。它只对自己的特征应用 W 和激活函数。',
      ),
    ],
  ],
  locations: t(
    '§2.2 and §3.1 for normalization and the two-layer network. Tables 1–2, §5 and §6.1 for split sizes, runs and baselines.',
    '归一化与两层网络见第 2.2 和 3.1 节。划分、运行次数与基线见表 1–2、第 5 节及第 6.1 节。',
  ),
} satisfies Review;
