import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'translating-embeddings-modeling-multi-relational',
  edition: 'NeurIPS 2013',
  question: t('Can a relation be represented by one arrow?', '一种关系能用一支箭头表示吗？'),
  baseline: t(
    'Think of a map in which adding the same arrow to each city should bring it near its country. TransE gives an entity a point and a relation a displacement. To answer a missing-tail query, translate the head and rank candidate entities by distance to the landing point.',
    '想象一张地图，给每座城市加同一支箭头，就应该落在它所属国家附近。TransE 用点表示实体，用位移表示关系。回答缺尾实体的问题时，先平移头实体，再按到落点的距离给候选排序。',
  ),
  mechanism: t(
    'For a recorded triple (h,r,t) measure the L1 or L2 norm of h + r − t. Replace the head or tail to construct a comparison triple with distance d′. A margin loss pays whenever the recorded triple fails to be closer by at least γ. Training also constrains entity norms. At evaluation a small distance receives a high rank.',
    '对已记录三元组 (h,r,t)，用 L1 或 L2 范数衡量 h + r − t。替换头或尾构造距离为 d′ 的对照三元组。若已记录项没有至少近 γ，间隔损失就要付代价。训练还约束实体范数。评测时距离小的排前面。',
  ),
  formula: String.raw`\begin{aligned}d(h,r,t)&=\|h+r-t\|_p,\quad p\in\{1,2\}\\\ell&=\max(0,\gamma+d(h,r,t)-d')\\\hat t&\in\arg\min_{u\in E}\|h+r-u\|_p\end{aligned}`,
  walk: t(
    'On a number line let the head be 2 and the relation +3. The target 5.5 is 0.5 from the translated point. Another target at 6 is 1 away. With γ = 1 the ranking is correct but the loss remains 0.5. The example omits the training norm constraint.',
    '在数轴上令头实体为 2，关系为 +3。目标 5.5 离落点 0.5，另一目标 6 距离为 1。取 γ = 1 时排名正确，损失仍为 0.5。例子省略训练时的范数约束。',
  ),
  experiment: t(
    'Table 3 ranks candidates for missing entities. Raw evaluation includes all ranked replacements. Filtered evaluation removes other triples known to be true before determining the test triple’s rank. On WordNet, TransE obtains 75.4% raw Hits@10 and 89.2% filtered. Hits@10 counts a result when the answer ranks among the first ten.',
    '表 3 给缺失实体的候选排序。原始评测考虑所有替换。过滤评测在确定测试三元组名次前，移去其他已知真实三元组。WordNet 上 TransE 的原始 Hits@10 为 75.4%，过滤后为 89.2%。Hits@10 统计正确答案排进前十的比例。',
  ),
  comparison: {
    kind: 'reported',
    title: t(
      'How well did the models rank Freebase answers?',
      '这些模型给 Freebase 答案排得怎样？',
    ),
    metric: t('FB15k filtered Hits@10', 'FB15k 过滤后前十命中率'),
    unit: '%',
    precision: 1,
    direction: 'higher',
    rows: [
      [t('LFM', 'LFM'), 33.1],
      [t('SE', 'SE'), 39.8],
      [t('RESCAL', 'RESCAL'), 44.1],
      [t('TransE', 'TransE'), 47.1],
    ],
    pair: [0, 3],
    at: t('Table 3, FB15k only, filtered Hits@10 column', '表 3，只取 FB15k 的过滤后 Hits@10 列'),
  },
  interpretation: t(
    'The lead over RESCAL is 3 points. Even the highest displayed score leaves over half the answers outside the first ten. The million-entity FB1M result is reported under a raw protocol, so it cannot fill this filtered column.',
    '领先 RESCAL 3 个百分点。即便图里最高分，仍有一半以上答案排在十名之外。百万实体的 FB1M 结果按原始协议报告，不能拿来填这个过滤列。',
  ),
  caveat: t(
    'One head and relation produce one destination. Several valid tails far apart cannot all be close to it. A missing edge in a knowledge base may also reflect incomplete recording, so a sampled alternative can be true.',
    '一对头实体与关系只产生一个落点。若多个正确尾实体相距很远，就不可能全都靠近它。知识库缺边还可能只是记录不全，抽到的替代项也可能是真的。',
  ),
  next: {
    title: 'Graph Attention Networks',
    url: 'https://arxiv.org/pdf/1710.10903v3',
    guide: 'graph-attention-networks',
    where: t(
      'Graph Attention Networks, neighborhood aggregation in Section 2',
      '图注意力网络，第 2 节邻域汇总',
    ),
    lesson: t(
      'TransE assigns one learned displacement to a relation. Graph attention updates a node using neighbors. Compare scoring a candidate edge with computing a node representation from already observed edges.',
      'TransE 为关系学习一个位移。图注意力让节点根据邻居更新。可以比较给候选边打分与利用已有边计算节点表示。',
    ),
  },
  checks: [
    [
      t(
        'Would adding the same offset to every entity change distances?',
        '给所有实体加上同一个偏移会改变距离吗？',
      ),
      t(
        'In the score alone, the head and tail offsets cancel. A separate entity norm constraint need not survive this transformation.',
        '单看打分，头尾偏移会抵消。独立的实体范数约束却未必保持。',
      ),
    ],
    [
      t('Does filtering improve the trained model?', '过滤让训练出的模型变好了吗？'),
      t(
        'It changes the evaluation candidate set. The learned coordinates and resulting distances can stay identical.',
        '它改变的是评测候选集。学到的坐标和距离都可以不变。',
      ),
    ],
  ],
  locations: t(
    'Algorithm 1 and the margin objective on p. 3, Table 3 and Section 4.3 on p. 6.',
    '第 3 页算法 1 与间隔目标、第 6 页表 3 和第 4.3 节。',
  ),
  model: trace(
    'experiment',
    t('When is the margin satisfied?', '何时间隔才足够？'),
    t('Other tail position', '另一尾实体位置'),
    t(
      'Use head 2, relation +3 and recorded tail 5.5. Move a comparison tail along the line with margin 1. Ignore norm constraints for this distance example.',
      '取头实体 2、关系 +3、已记录尾实体 5.5。在数轴上移动对照尾实体，间隔设 1。此距离例子忽略范数约束。',
    ),
    6,
    [2.0, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 6.5, 7.0, 8.0],
    { label: t('Landing point', '平移落点'), tex: String.raw`2+3`, compute: (_x) => 2 + 3 },
    {
      label: t('Alternative distance', '替代项距离'),
      tex: String.raw`\lvert @a-@x\rvert`,
      compute: (x, a) => Math.abs(a - x),
    },
    {
      label: t('Margin loss', '间隔损失'),
      tex: String.raw`\max(0,1+0.5-@b)`,
      compute: (_x, _a, b) => Math.max(0, 1 + 0.5 - b),
    },
  ),
} satisfies Review;
