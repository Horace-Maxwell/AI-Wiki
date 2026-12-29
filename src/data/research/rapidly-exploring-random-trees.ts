import { t, type Review } from './review';
import { trace } from '../../lib/paper-trace';
export default {
  id: 'rapidly-exploring-random-trees',
  edition: 'Iowa State University Technical Report 1998',
  question: t(
    'Why does a tree grown at random keep reaching into empty space?',
    '随机生长的树为什么总往空地伸？',
  ),
  baseline: t(
    'Pick an existing vertex uniformly and most growth attempts start where the tree is already dense. A rapidly exploring random tree samples a place in the state space first. The nearest vertex earns the chance to extend. One isolated vertex can win a large fraction of those draws.',
    '若等概率抽已有顶点，多数扩展会从树已很密的地方开始。快速探索随机树先在状态空间抽一个位置，离它最近的顶点才获得扩展机会。一个孤立顶点能赢下很大一片区域里的抽样。',
  ),
  mechanism: t(
    'Draw z and minimize distance ρ over tree vertices V. Choose a feasible control u that steers toward z. Propagate the dynamics for a short interval, checking constraints along the motion. The Euler step shown here is one approximation. Under uniform sampling the chance of choosing vertex v equals the fraction of the sampling region Ω occupied by its nearest-point cell, ignoring ties of zero volume.',
    '抽取 z，在树的顶点集 V 中找到距离 ρ 最小的点。选择朝 z 靠近的可行控制 u，沿动力学推进一小段时间，途中检查约束。下式用欧拉步近似。在均匀采样下，忽略体积为零的平局边界，选中顶点 v 的概率就是其最近点区域在采样域 Ω 中的体积占比。',
  ),
  formula: String.raw`\begin{aligned}v&=\arg\min_{w\in V}\rho(w,z)\\x_{\rm new}&\approx v+\Delta t\,f(v,u)\\P(v)&=\frac{\operatorname{vol}(\operatorname{Vor}(v)\cap\Omega)}{\operatorname{vol}(\Omega)}\end{aligned}`,
  walk: t(
    'Place vertices at 1, 3 and 9 on the interval from 0 to 10. Neighboring midpoints are 2 and 6. The right vertex therefore wins every draw above 6, with probability 0.4. Selecting one of three vertices uniformly would give it only one third.',
    '在 0 到 10 的区间上放三个顶点 1、3、9。相邻中点是 2 和 6。抽样超过 6 都会选最右顶点，概率为 0.4。若直接等概率选三个顶点，它只有三分之一的机会。',
  ),
  experiment: t(
    'In the open planar experiments, paths back to the root averaged roughly 1.3 to 2.0 times the optimal length across the reported settings. The report also illustrates a car constrained to forward motion and left turns in clutter. It supplies example trajectories without a time-to-solution distribution.',
    '在空旷平面实验的不同设置下，沿树回根的路径长度平均约为最优长度的 1.3 到 2.0 倍。报告还展示一辆只能前进和左转的车在障碍物间穿行。文中给出了轨迹示例，没有给出求解耗时的分布。',
  ),
  comparison: {
    kind: 'example',
    title: t('Which vertex gets the next attempt?', '下一次谁有机会扩展？'),
    metric: t('Selection probability', '选中概率'),
    unit: '%',
    precision: 0,
    direction: 'neutral',
    rows: [
      [t('Vertex 1', '顶点 1'), 20.0],
      [t('Vertex 3', '顶点 3'), 40.0],
      [t('Vertex 9', '顶点 9'), 40.0],
    ],
    pair: [0, 2],
    at: t(
      'Uniform draws from 0 to 10, absolute distance and fixed vertices',
      '在 0 到 10 间均匀采样，使用绝对距离，固定三个顶点',
    ),
  },
  interpretation: t(
    'The middle and right cells each cover 4 units for different reasons. One has room on both sides and the other runs up to the edge. The chances change after each insertion.',
    '中间和右边的区域各长 4，原因却不同。一个两边都有空间，另一个一直延伸到边界。每加入一个点，概率都可能改变。',
  ),
  caveat: t(
    'A large cell gives many attempts. A wall or steering constraint can still block nearly all of them. Euclidean closeness may poorly predict the travel cost of a car that cannot reverse.',
    '区域大，尝试机会就多。墙壁或转向限制仍可能挡住几乎所有尝试。对不能倒车的车辆，欧氏距离近也可能要绕很远。',
  ),
  next: {
    title: 'A Formal Basis for the Heuristic Determination of Minimum Cost Paths',
    url: 'https://ai.stanford.edu/~nilsson/OnlinePubs-Nils/PublishedPapers/astar.pdf',
    guide: 'formal-basis-heuristic-determination-minimum',
    where: t('A formal basis for A*, Theorem 1', 'A* 理论基础，定理 1'),
    lesson: t(
      'A* ranks paths in a graph using cost so far and an estimate of remaining cost. Its optimality argument requires conditions on that estimate. The tree here constructs new states and favors exploration. Cell size gives no lower bound on route cost.',
      'A* 在图上用累计代价和剩余代价估计来排序，最优性论证要求估计满足条件。这里的树会创造新状态并鼓励探索。区域大小不能给出路径代价的下界。',
    ),
  },
  checks: [
    [
      t('Does a sample become the next vertex?', '样本一定会成为新顶点吗？'),
      t(
        'Only if reachable under the extension rule. A short motion may merely approach it. The sample can guide the search even when it lies behind an obstacle.',
        '只有扩展规则允许到达时才会。短暂运动可能只是靠近它。即使样本落在障碍物背后，也能引导搜索。',
      ),
    ],
    [
      t('What changes under nonuniform draws?', '非均匀采样会改变什么？'),
      t(
        'The cells still describe nearest neighbors. Integrate the sampling density over each cell to get its probability instead of dividing lengths.',
        '最近邻的分区仍然有效。要算概率，改为对每个区域内的采样密度积分，不能直接用长度之比。',
      ),
    ],
  ],
  locations: t(
    'Section 2 and GENERATE_RRT, Section 3 on the Voronoi argument and path lengths, Section 4 on constrained examples.',
    '第 2 节与 GENERATE_RRT、第 3 节最近点分区和路径长度、第 4 节受约束实例。',
  ),
  model: trace(
    'argument',
    t('How much territory does the right vertex own?', '最右顶点能分到多大区域？'),
    t('Middle vertex', '中间顶点'),
    t(
      'Keep vertices 1 and 9 fixed. Slide the middle vertex. Uniform samples on the interval go to the nearest vertex. Watch the right cell shrink as its neighbor approaches.',
      '固定顶点 1 和 9，移动中间顶点。区间里均匀抽到的样本归最近的点。观察邻居靠近时右侧区域如何缩小。',
    ),
    2,
    [1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 8.5],
    {
      label: t('Right boundary of middle cell', '中间区域右界'),
      tex: String.raw`\frac{@x+9}{2}`,
      compute: (x) => (x + 9) / 2,
    },
    {
      label: t('Right cell length', '最右区域长度'),
      tex: String.raw`10-@a`,
      compute: (_x, a) => 10 - a,
    },
    {
      label: t('Selection probability', '选中概率'),
      tex: String.raw`\frac{@b}{10}`,
      compute: (_x, _a, b) => b / 10,
    },
  ),
} satisfies Review;
