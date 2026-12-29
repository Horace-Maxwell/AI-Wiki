import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'density-based-algorithm-discovering-clusters',
  edition: 'KDD 1996',
  question: t(
    'Can a cluster bend around a corner without breaking in two?',
    '一团点能拐个弯还算同一簇吗？',
  ),
  baseline: t(
    'A crescent has a center that may lie in empty space. Assigning points to their nearest center can cut the crescent in half. DBSCAN follows a chain of sufficiently crowded neighborhoods. The chain can turn as it goes.',
    '月牙的中心可能落在空处。按最近中心分配，月牙可能被切成两半。DBSCAN 沿足够密集的邻域组成的链前进，这条链可以一路转弯。',
  ),
  mechanism: t(
    'Draw a closed ball of radius ε around each point p, counting p itself. If the count reaches MinPts, p is a core point and can extend a cluster. A noncore point reached from a core can join as a border point but cannot carry expansion farther. Points left outside all clusters are noise.',
    '以每个点 p 为中心画半径 ε 的闭球，计数包含 p 自身。达到 MinPts 后，p 是能扩展簇的核心点。由核心点到达的非核心点可以作为边界点加入，却不能继续扩展。最终未落入任何簇的点是噪声。',
  ),
  formula: String.raw`\begin{aligned}N_\epsilon(p)&=\{q\in D:d(p,q)\le\epsilon\}\\{\rm core}(p)&\iff |N_\epsilon(p)|\ge {\rm MinPts}\\p\to q&\iff {\rm core}(p)\ \land\ q\in N_\epsilon(p)\end{aligned}`,
  walk: t(
    'Place points at 0, 1, 2, 3 and 7 on a line. With ε = 1 and MinPts = 3, the two middle points 1 and 2 are cores. The ends 0 and 3 join their cluster as borders. The isolated point 7 is noise. The arrow from 1 to 0 cannot be reversed.',
    '在直线上放 0、1、2、3、7 五个点。ε = 1、MinPts = 3 时，中间的 1 和 2 是核心点。两端的 0、3 作为边界加入。孤立的 7 是噪声。从 1 到 0 的箭头无法反过来。',
  ),
  experiment: t(
    'Section 5 compares shapes on three synthetic sets by visual inspection. The runtime test instead samples California landmark records from the SEQUOIA 2000 benchmark. For 12,512 records the authors report 41.7 seconds for DBSCAN versus 80,638 for CLARANS on their setup.',
    '第 5 节通过目视比较三个合成集上的形状。运行时间测试则抽取 SEQUOIA 2000 基准中的加州地标记录。12,512 条记录时，作者在其设置下报告 DBSCAN 为 41.7 秒，CLARANS 为 80,638 秒。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How did runtime grow on the larger samples?', '较大样本上的耗时怎样增长？'),
    metric: t('DBSCAN runtime', 'DBSCAN 耗时'),
    unit: ' s',
    precision: 1,
    direction: 'lower',
    rows: [
      [t('7,820', '7,820'), 24.5],
      [t('8,937', '8,937'), 28.2],
      [t('10,426', '10,426'), 32.7],
      [t('12,512', '12,512'), 41.7],
    ],
    pair: [0, 3],
    at: t(
      'Table 1, seconds by number of sampled locations, original hardware and setup',
      '表 1，按抽样地点数比较秒数，使用原论文硬件与设置',
    ),
  },
  interpretation: t(
    'The last sample contains about 60% more records than the first and takes about 70% longer. These timings describe this indexed spatial workload. They cannot establish a worst-case complexity bound.',
    '末组比首组多约 60% 的记录，耗时多约 70%。这些时间描述本次有索引的空间任务，无法证明最坏情形的复杂度界。',
  ),
  caveat: t(
    'Range queries can become expensive in many dimensions or when neighborhoods cover most data. One global radius can merge nearby dense groups or fragment sparse ones. A border point shared by two clusters can depend on traversal order.',
    '高维或邻域覆盖大部分数据时，范围查询会很昂贵。统一半径可能合并相邻密集群体，或拆散稀疏群体。两个簇共享的边界点可能因遍历顺序而归属不同。',
  ),
  next: {
    title: 'Nearest Neighbor Pattern Classification',
    url: 'https://isl.stanford.edu/~cover/papers/transIT/0021cove.pdf',
    guide: 'nearest-neighbor-pattern-classification',
    where: t(
      'Nearest Neighbor Pattern Classification, distance and local decisions',
      '最近邻模式分类，距离与局部决策',
    ),
    lesson: t(
      'Compare asking how far to go to collect k neighbors with fixing the radius and asking how many points lie inside. The latter count controls connectivity here without using labels.',
      '比较两个问题，收集 k 个邻居要走多远，以及固定半径后有多少点在内。这里后者在没有标签时决定连通性。',
    ),
  },
  checks: [
    [
      t(
        'If ε increases, can a core point cease being a core with MinPts fixed?',
        '固定 MinPts，增大 ε 会使核心点失去核心资格吗？',
      ),
      t(
        'No. Its neighborhood only grows or stays fixed. Its cluster may nevertheless merge with another one.',
        '不会。邻域只会扩大或不变。但所在簇仍可能与其他簇合并。',
      ),
    ],
    [
      t(
        'Why might an isolated chain of border points fail to link two clusters?',
        '一串边界点为什么未必连通两个簇？',
      ),
      t(
        'Each step that extends a reachability chain must start at a core. A border can be the last step’s destination only.',
        '可达链上继续延伸的每一步都必须从核心出发。边界只能当作最后一步的终点。',
      ),
    ],
  ],
  locations: t(
    'Definitions in Section 3, the expansion algorithm in Section 4 and Table 1 on p. 6.',
    '第 3 节定义、第 4 节扩展算法与第 6 页表 1。',
  ),
  model: trace(
    'experiment',
    t('When does position 1 become a core?', '位置 1 何时变为核心？'),
    t('Radius ε', '半径 ε'),
    t(
      'Use the points 0, 1, 2, 3 and 7. From 1 the distances, counting itself, are 0, 1, 1, 2 and 6. A nonnegative count margin passes MinPts = 3.',
      '取点 0、1、2、3、7。从 1 出发含自身，距离为 0、1、1、2、6。计数余量非负就达到 MinPts = 3。',
    ),
    3,
    [0.1, 0.5, 0.9, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0],
    {
      label: t('Self and nearest pair', '自身与最近两点'),
      tex: String.raw`1+2\mathbf1[@x\ge1]`,
      compute: (x) => (x >= 1 ? 3 : 1),
    },
    {
      label: t('Total in ball', '球内总数'),
      tex: String.raw`@a+\mathbf1[@x\ge2]+\mathbf1[@x\ge6]`,
      compute: (x, a) => a + (x >= 2 ? 1 : 0) + (x >= 6 ? 1 : 0),
    },
    { label: t('Count margin', '计数余量'), tex: String.raw`@b-3`, compute: (_x, _a, b) => b - 3 },
  ),
} satisfies Review;
