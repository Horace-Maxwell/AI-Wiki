import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'efficient-robust-approximate-nearest-neighbor',
  edition: 'arXiv 1603.09320v4',
  question: t(
    'Why take a long jump before looking for the closest neighbor?',
    '找最近邻，为什么先跳一大步？',
  ),
  baseline: t(
    'A graph connecting each address only to houses next door is useful for finding a nearby doorstep but slow for crossing a city. Hierarchical navigable small world graphs (HNSW) keep sparse upper layers for long moves and a dense base layer for a more careful local search.',
    '若每个地址只连到隔壁几户，找附近门牌很方便，穿过城市却慢。分层可导航小世界图（HNSW）让稀疏高层承担远跳，较密的底层负责仔细查找附近候选。',
  ),
  mechanism: t(
    'Each indexed vector receives a random maximum level L and belongs to every layer below it. Start high, move toward closer neighbors and descend. At the base keep a bounded candidate search controlled by ef. The construction parameter efConstruction controls a different search while inserting nodes. M sets a connection budget and influences level spacing.',
    '每个索引向量随机得到最高层 L，并出现在它下方所有层。从高处出发，向更近邻居移动再下降。底层用 ef 控制候选搜索宽度。建图参数 efConstruction 控制的是插入节点时的另一种搜索。M 规定连接预算，也影响层间疏密。',
  ),
  formula: String.raw`\begin{aligned}U&\sim{\rm Uniform}(0,1),\quad L=\lfloor-m_L\log U\rfloor\\P(L\ge\ell)&=e^{-\ell/m_L}=M^{-\ell},\qquad m_L=1/\log M\\\mathbb E N_\ell&=N/M^\ell\end{aligned}`,
  walk: t(
    'With 65,536 vectors and M = 16, the expected layer counts are 65,536 at level zero, 4,096 at level one, 256 at level two and 16 at level three. Random draws can leave the highest layers empty. These counts are not the number of distance evaluations.',
    '若有 65,536 个向量、M = 16，零层期望 65,536 个，一层 4,096 个，二层 256 个，三层 16 个。随机抽取可能让最高几层为空。这些数目不等于距离计算次数。',
  ),
  experiment: t(
    'Table 3 uses 200 million SIFT vectors from a billion-vector collection. With M = 16, HNSW build times are 5.6 hours for efConstruction = 500 and 42 minutes for 40. Both list a memory figure of 64 in the table’s Gb column. The compared Faiss configurations use 30 and 23.5 in that column.',
    '表 3 从十亿级 SIFT 集合取 2 亿个向量。M = 16 时，HNSW 建图在 efConstruction = 500 时用 5.6 小时，取 40 时用 42 分钟。原表 Gb 内存列两者都为 64。对比的两种 Faiss 配置该列为 30 和 23.5。',
  ),
  comparison: {
    kind: 'reported',
    title: t('How long did each index take to build?', '各个索引构建了多久？'),
    metric: t('Index build time in minutes', '索引构建时间（分钟）'),
    unit: ' min',
    precision: 0,
    direction: 'lower',
    rows: [
      [t('Faiss OPQ64', 'Faiss OPQ64'), 720.0],
      [t('Faiss OPQ32', 'Faiss OPQ32'), 660.0],
      [t('HNSW · efC 500', 'HNSW · efC 500'), 336.0],
      [t('HNSW · efC 40', 'HNSW · efC 40'), 42.0],
    ],
    pair: [0, 3],
    at: t(
      'Table 3, 200M SIFT subset, source hours converted to minutes',
      '表 3，2 亿 SIFT 子集，原表小时换算为分钟',
    ),
  },
  interpretation: t(
    'Reducing construction breadth from 500 to 40 gives an eightfold build-time difference in these runs. It may also change graph quality. To compare serving performance, fix recall and report query time, memory and index build cost together.',
    '建图搜索宽度从 500 降到 40，本次构建时间相差八倍。图质量也可能改变。比较服务性能时，应对齐召回率，同时报告查询时间、内存与建图开销。',
  ),
  caveat: t(
    'Greedy descent can miss a true neighbor. The distance distribution, intrinsic dimension and memory budget matter. The paper leaves updates and deletion as further work. A static benchmark does not measure a changing collection.',
    '贪心下降可能错过真实近邻。距离分布、内在维度和内存预算都重要。论文将更新与删除留给后续工作。静态基准没有衡量变化中的集合。',
  ),
  next: {
    title: 'Nearest Neighbor Pattern Classification',
    url: 'https://isl.stanford.edu/~cover/papers/transIT/0021cove.pdf',
    guide: 'nearest-neighbor-pattern-classification',
    where: t(
      'Nearest Neighbor Pattern Classification, the single-neighbor rule',
      '最近邻模式分类，单近邻规则',
    ),
    lesson: t(
      'That analysis assumes access to the nearest sample. Approximate indexing adds another source of error. Measure recall against an exact search separately from the downstream classifier’s accuracy.',
      '该分析假设能找到最近样本。近似索引带来另一层误差。应先对照精确搜索测召回，再单独看下游分类准确率。',
    ),
  },
  checks: [
    [
      t('What does an expected count below one mean?', '期望数小于一是什么意思？'),
      t(
        'Some random graphs have no nodes at that level. The mean over many graphs can be fractional even though each count is an integer.',
        '有些随机图在该层没有节点。每张图的计数是整数，多张图的均值可以是小数。',
      ),
    ],
    [
      t('Does increasing query ef rebuild the index?', '增大查询 ef 会重建索引吗？'),
      t(
        'No. It changes how broadly a query explores the existing graph. The construction setting changes how the graph was built.',
        '不会。它改变查询探索现有图的宽度。建图设置才会改变图的构造过程。',
      ),
    ],
  ],
  locations: t(
    'Insertion and layer search on pp. 4–5, Section 5.3 and Table 3 on p. 10.',
    '第 4–5 页插入与分层搜索、第 5.3 节及第 10 页表 3。',
  ),
  model: trace(
    'system',
    t('How many vectors reach a high layer?', '多少向量能到达高层？'),
    t('Layer ℓ', '层号 ℓ'),
    t(
      'Use N = 65,536 and M = 16 with mL = 1/log M. Compute the expected number present in the chosen layer, including nodes also present higher up.',
      '取 N = 65,536、M = 16、mL = 1/log M。计算指定层的期望节点数，包含也出现在更高层的节点。',
    ),
    2,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0],
    { label: t('Thinning factor', '稀疏倍数'), tex: String.raw`16^{@x}`, compute: (x) => 16 ** x },
    { label: t('Layer probability', '到达概率'), tex: String.raw`1/@a`, compute: (_x, a) => 1 / a },
    {
      label: t('Expected nodes', '期望节点数'),
      tex: String.raw`65536\cdot @b`,
      compute: (_x, _a, b) => 65536 * b,
    },
  ),
} satisfies Review;
