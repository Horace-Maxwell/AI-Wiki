import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'formal-basis-heuristic-determination-minimum',
  edition: 'IEEE Transactions on Systems Science and Cybernetics, 1968',
  fullText: 'https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf',
  question: t(
    'Why can finding a route to the goal be too early to stop?',
    '已经找到通往目标的路，为什么还不能停？',
  ),
  baseline: t(
    'A navigation program has a complete route costing 10. It has also reached a junction for 4, and the remaining trip from that junction costs at least 3. The second route might still cost only 7. A* compares finished and unfinished routes using the same unit of cost.',
    '导航程序已有一条总代价 10 的完整路线。它还花了 4 到达某个路口，从那里到终点至少要 3。第二条路仍可能总共只需 7。A* 用同一种代价单位比较完整与未完成路线。',
  ),
  mechanism: t(
    'Let g be the cheapest known cost to reach a node and h a lower bound on remaining cost. Expand a frontier node with minimum f = g + h. Update a neighbor whenever a cheaper path is found. A consistent h cannot drop by more than the cost of one edge. That makes f nondecreasing along a path and removes the need to reopen expanded nodes under the usual graph search rules.',
    '设 g 为到达节点的已知最低代价，h 为余下代价的下界。扩展边界上 f = g + h 最小的节点。发现更便宜的路径就更新邻居。一致的 h 沿一条边下降不能超过边代价。于是同一路径上的 f 不会下降，在通常的图搜索规则下无需重开已扩展节点。',
  ),
  formula: String.raw`\begin{aligned}f(n)&=g(n)+h(n),\qquad 0\le h(n)\le h^\star(n)\\h(u)&\le c(u,v)+h(v)\\g(v)=g(u)+c(u,v)&\ \Longrightarrow\ f(v)\ge f(u)\end{aligned}`,
  walk: t(
    'The graph has a direct edge S to G costing 10 and a path S to A to G costing 4 + 3. With h(A) = 3, A has priority 7 and the queued goal has 10. Expanding A lowers the goal’s cost to 7. With the false estimate h(A) = 8, A has priority 12 and the expensive goal can be removed first.',
    '图中有一条 S 到 G 的直边，代价为 10。另有 S 经 A 到 G 的路，代价为 4 + 3。取 h(A) = 3，A 的优先值为 7，队列中的目标为 10。扩展 A 后目标代价降至 7。若误估 h(A) = 8，A 的优先值就成了 12，昂贵的目标可能先出队。',
  ),
  experiment: t(
    'Before an optimal goal is selected, some frontier node along an optimal route has f no larger than the optimal cost, provided improved paths are handled correctly. A more expensive goal with h = 0 therefore cannot win. The paper assumes finite branching and an edge cost bounded away from zero. With admissibility alone improved paths may require reopening.',
    '只要正确处理改进路径，在选出最优目标前，总有一个最优路线上的边界节点，其 f 不超过最优代价。因此 h = 0 且更贵的目标不可能先胜出。论文假设分支有限，边代价有严格正下界。若只保证可采纳性，改进路径可能需要重开节点。',
  ),
  comparison: {
    kind: 'example',
    title: t('How does the estimate change A’s queue priority?', '估计值如何改变 A 的出队优先值？'),
    metric: t('Priority f at A, smaller goes first', 'A 的优先值 f，较小者先出队'),
    unit: '',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('h = 0', 'h = 0'), 4.0],
      [t('h = 3', 'h = 3'), 7.0],
      [t('h = 5', 'h = 5'), 9.0],
      [t('h = 6', 'h = 6'), 10.0],
      [t('h = 8', 'h = 8'), 12.0],
    ],
    pair: [0, 4],
    at: t(
      'Fixed g(A) = 4, direct goal priority 10, true remaining cost 3',
      '固定 g(A) = 4，直达目标优先值 10，真实余下代价 3',
    ),
  },
  interpretation: t(
    'At h = 5 the estimate already violates the lower-bound requirement, but A still wins. At 6 it ties the goal. A violation removes a guarantee without forcing failure in every instance.',
    'h = 5 时估计已违反下界要求，A 仍能先出队。到 6 则和目标平局。违规会让保证失效，却未必每次都导致错误。',
  ),
  caveat: t(
    'A strong bound may take longer to compute than the expansions it saves. Equal priorities also make tie handling important. An expansion-count theorem needs a stated class of algorithms and information assumptions before it can support an efficiency claim.',
    '很强的下界可能比它省下的扩展更费时。优先值相同时还要考虑破平局规则。用扩展次数定理主张效率之前，必须说明算法类别与可用信息的假设。',
  ),
  next: {
    title: 'Rapidly-Exploring Random Trees: A New Tool for Path Planning',
    url: 'https://lavalle.pl/papers/Lav98c.pdf',
    guide: 'rapidly-exploring-random-trees',
    where: t('Rapidly-Exploring Random Trees, Section 3', '《快速探索随机树》第 3 节'),
    lesson: t(
      'A* ranks a frontier by a route-cost bound. The random tree instead chooses a nearby vertex relative to a sampled state. A state-space distance useful for exploration need not be a valid bound on remaining travel cost.',
      'A* 用路径代价的界给边界排序。随机树根据抽样状态选择附近顶点。能指导探索的状态空间距离未必是余下行程代价的有效下界。',
    ),
  },
  checks: [
    [
      t('What does setting every estimate to zero buy us?', '把估计全设为零会怎样？'),
      t(
        'With nonnegative edges the estimate is consistent. Nodes are prioritized by known path cost alone, giving uniform-cost search.',
        '边代价非负时，这个估计一致。节点仅按已知路径代价排序，就得到一致代价搜索。',
      ),
    ],
    [
      t(
        'Why test for success when a goal is removed from the queue?',
        '为什么要等目标出队再判成功？',
      ),
      t(
        'A newly generated goal can still be expensive. Removing a minimum-priority goal lets us compare its actual cost to every surviving lower bound.',
        '刚生成的目标可能很贵。取出优先值最小的目标时，才能把它的实际代价和仍在队列中的下界逐一比较。',
      ),
    ],
  ],
  locations: t(
    'Theorem 1, Section III-B on consistency and the no-reopening corollary, Section IV on efficiency and ties.',
    '定理 1、第 III-B 节一致性和无需重开的推论、第 IV 节效率与平局。',
  ),
  model: trace(
    'proof',
    t('At what estimate does this search go wrong?', '估到多少时搜索会走错？'),
    t('Estimate at A', 'A 处的估计'),
    t(
      'Use S to G at cost 10, S to A at 4 and A to G at 3. Favor the goal on a priority tie. Values above 3 deliberately violate admissibility. Compare the returned cost with the optimum 7.',
      'S 到 G 花 10，S 到 A 花 4，A 到 G 花 3。优先值并列时先选目标。高于 3 的估计故意违反可采纳性。将返回代价与最优值 7 比较。',
    ),
    3,
    [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    { label: t('Priority of A', 'A 的优先值'), tex: String.raw`4+@x`, compute: (x) => 4 + x },
    {
      label: t('Expand A first', '先扩展 A 的标志'),
      tex: String.raw`\mathbf1[@a<10]`,
      compute: (_x, a) => (a < 10 ? 1 : 0),
    },
    {
      label: t('Returned route cost', '返回路线代价'),
      tex: String.raw`10-3\cdot @b`,
      compute: (_x, _a, b) => 10 - 3 * b,
    },
  ),
} satisfies Review;
