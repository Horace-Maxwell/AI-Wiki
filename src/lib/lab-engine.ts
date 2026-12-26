import type { Bilingual } from './types';
export interface Point {
  x: number;
  y: number;
  group?: number;
  label?: string;
}
export interface LabResult {
  points?: Point[];
  /** Intermediate values from the same run as the answer, for interactive inspection. */
  trace?: {
    visits?: number[];
    frontier?: { cell: number; distance: number; estimate: number }[][];
    solution?: number[];
    left?: number[][];
    links?: [number, number, number][];
    input?: number[][];
    kernel?: number[][];
    before?: Point[];
    assignment?: number[];
    coefficients?: number[];
    domains?: number[][][];
    directions?: number[][];
    pulls?: { arm: number; reward: number; estimate: number }[];
    initial?: string[][];
    pairs?: { pair: string[]; count: number }[][];
    words?: string[][][];
    output?: number[][];
    qUpdate?: {
      from: number;
      action: number;
      to: number;
      reward: number;
      old: number;
      future: number;
      target: number;
      value: number;
    };
  };
  line?: Point[];
  matrix?: number[][];
  rowLabels?: string[];
  columnLabels?: string[];
  steps?: string[];
  stats: { label: Bilingual; value: number | string }[];
  note: Bilingual;
}
const stat = (zh: string, en: string, value: number | string) => ({ label: { zh, en }, value });
const note = (zh: string, en: string) => ({ zh, en });
export function seeded(seed: number) {
  let state = seed >>> 0;
  return () => {
    state = (1664525 * state + 1013904223) >>> 0;
    return state / 4294967296;
  };
}
const normal = (r: () => number) =>
  Math.sqrt(-2 * Math.log(Math.max(r(), 1e-12))) * Math.cos(2 * Math.PI * r());
export function softmax(xs: number[], temperature = 1) {
  if (!(temperature > 0) || !xs.length || xs.some((x) => !Number.isFinite(x)))
    throw Error('Invalid softmax input');
  const m = Math.max(...xs);
  const es = xs.map((x) => Math.exp((x - m) / temperature)),
    s = es.reduce((a, b) => a + b, 0);
  return es.map((x) => x / s);
}
export function bayes(prior: number, sensitivity: number, fpr: number) {
  if ([prior, sensitivity, fpr].some((p) => p < 0 || p > 1 || !Number.isFinite(p)))
    throw Error('Invalid probability');
  const e = prior * sensitivity + (1 - prior) * fpr;
  if (e === 0) throw Error('Zero-probability evidence');
  return (prior * sensitivity) / e;
}
export const gini = (ys: number[]) =>
  ys.length
    ? 1 - [0, 1].reduce((s, k) => s + (ys.filter((y) => y === k).length / ys.length) ** 2, 0)
    : 0;
const samplePoints = () => {
  const r = seeded(19);
  return Array.from({ length: 45 }, (_, i) => ({
    x: ((i % 3) - 1) * 1.8 + normal(r) * 0.5,
    y: (i % 3 === 1 ? 1.5 : -0.7) + normal(r) * 0.5,
    group: i % 3,
  }));
};
const squared = (p: Point, q: Point) => (p.x - q.x) ** 2 + (p.y - q.y) ** 2;
function solve(matrix: number[][], vector: number[]) {
  const a = matrix.map((row, i) => [...row, vector[i]]),
    n = a.length;
  for (let i = 0; i < n; i++) {
    let pivot = i;
    for (let j = i + 1; j < n; j++) if (Math.abs(a[j][i]) > Math.abs(a[pivot][i])) pivot = j;
    [a[i], a[pivot]] = [a[pivot], a[i]];
    if (Math.abs(a[i][i]) < 1e-14) throw Error('Singular system');
    const d = a[i][i];
    for (let k = i; k <= n; k++) a[i][k] /= d;
    for (let j = 0; j < n; j++)
      if (j !== i) {
        const f = a[j][i];
        for (let k = i; k <= n; k++) a[j][k] -= f * a[i][k];
      }
  }
  return a.map((row) => row[n]);
}
export function runLab(id: string, a: number, b: number): LabResult {
  if (!Number.isFinite(a) || !Number.isFinite(b)) throw Error('Finite inputs required');
  switch (id) {
    case 'projection': {
      const theta = (a * Math.PI) / 180,
        u = { x: Math.cos(theta), y: Math.sin(theta) },
        v = { x: 2, y: b },
        dot = v.x * u.x + v.y * u.y,
        p = { x: dot * u.x, y: dot * u.y };
      return {
        points: [
          { ...v, group: 0, label: 'v' },
          { ...p, group: 1, label: 'projection' },
        ],
        line: [
          { x: -3 * u.x, y: -3 * u.y },
          { x: 3 * u.x, y: 3 * u.y },
        ],
        stats: [
          stat('投影长度', 'Signed projection', dot),
          stat('残差范数', 'Residual norm', Math.sqrt(squared(v, p))),
        ],
        note: note(
          '单位方向 u 上的投影为 (v·u)u，残差与方向正交。',
          'Projection onto a unit direction u is (v·u)u. The residual is orthogonal to u.',
        ),
      };
    }
    case 'bayes': {
      const p = bayes(a, 0.9, b);
      return {
        matrix: [
          [a * 0.9, a * 0.1],
          [(1 - a) * b, (1 - a) * (1 - b)],
        ],
        rowLabels: ['H', '¬H'],
        columnLabels: ['Alarm', 'No alarm'],
        stats: [
          stat('后验概率', 'Posterior probability', p),
          stat('报警概率', 'Alarm probability', a * 0.9 + (1 - a) * b),
        ],
        note: note(
          '真阳性率固定为 0.9。矩阵表示联合概率；后验等于左上格除以第一列的总和。',
          'Sensitivity is fixed at 0.9. Cells are joint probabilities; the posterior is the top-left cell divided by the first-column sum.',
        ),
      };
    }
    case 'gradient-descent': {
      let x = b;
      const points: Point[] = [];
      for (let i = 0; i < 20; i++) {
        points.push({ x, y: x * x, group: 0, label: String(i) });
        x -= a * 2 * x;
      }
      return {
        points,
        line: Array.from({ length: 81 }, (_, i) => ({ x: i / 10 - 4, y: (i / 10 - 4) ** 2 })),
        stats: [
          stat('20 步后位置', 'Position after 20 updates', x),
          stat('目标函数', 'Objective', x * x),
        ],
        note: note(
          String.raw`对 $f(x)=x^2$，每步把位置乘以 $1-2\eta$。当 $0<\eta<1$ 时收敛到零。若 $\eta=1$，非零起点会反复变号。若 $\eta>1$，它还会越走越远。`,
          String.raw`For $f(x)=x^2$, every step multiplies the position by $1-2\eta$. It converges to zero for $0<\eta<1$. At $\eta=1$ a nonzero start alternates signs. For $\eta>1$ its magnitude grows too.`,
        ),
      };
    }
    case 'overfitting': {
      const degree = Math.round(a),
        r = seeded(11),
        train = Array.from({ length: 14 }, (_, i) => {
          const x = -1 + (2 * i) / 13;
          return { x, y: Math.sin(3 * x) + b * normal(r), group: 0 };
        });
      const dim = degree + 1;
      const mat = Array.from({ length: dim }, (_, i) =>
        Array.from(
          { length: dim },
          (_, j) => train.reduce((s, p) => s + p.x ** (i + j), 0) + (i === j ? 1e-7 : 0),
        ),
      );
      const rhs = Array.from({ length: dim }, (_, i) =>
        train.reduce((s, p) => s + p.y * p.x ** i, 0),
      );
      const w = solve(mat, rhs),
        f = (x: number) => w.reduce((s, c, i) => s + c * x ** i, 0);
      const line = Array.from({ length: 101 }, (_, i) => {
        const x = -1 + (2 * i) / 100;
        return { x, y: f(x) };
      });
      return {
        points: train,
        trace: { coefficients: w },
        line,
        stats: [
          stat(
            '训练均方误差',
            'Training MSE',
            train.reduce((s, p) => s + (p.y - f(p.x)) ** 2, 0) / train.length,
          ),
          stat(
            '无噪声测试误差',
            'Noise-free test MSE',
            line.reduce((s, p) => s + (p.y - Math.sin(3 * p.x)) ** 2, 0) / line.length,
          ),
        ],
        note: note(
          '相同训练样本拟合不同阶数多项式。测试目标为已知的 sin(3x)，训练求解仅加入极小稳定项。',
          'The same samples fit different polynomial degrees. Test targets use the known sin(3x) function; a tiny ridge term stabilizes the solve.',
        ),
      };
    }
    case 'search': {
      const n = 6,
        walls = new Set([7, 13, 19, 25, 9, 10, 16, 22, 28, 4].slice(0, Math.round(a))),
        g = Array(36).fill(Infinity),
        parent = Array(36).fill(-1),
        open = [0],
        visited = new Set<number>();
      g[0] = 0;
      const frontier: { cell: number; distance: number; estimate: number }[][] = [];
      const visits: number[] = [];
      const h = (i: number) => 10 - Math.floor(i / n) - (i % n);
      while (open.length) {
        open.sort((x, y) => g[x] + b * h(x) - (g[y] + b * h(y)));
        frontier.push(open.map((cell) => ({ cell, distance: g[cell], estimate: h(cell) })));
        const v = open.shift()!;
        if (visited.has(v)) continue;
        visited.add(v);
        visits.push(v);
        if (v === 35) break;
        for (const next of [v - 1, v + 1, v - n, v + n]) {
          if (
            next < 0 ||
            next >= 36 ||
            walls.has(next) ||
            (Math.abs(next - v) === 1 && Math.floor(next / n) !== Math.floor(v / n))
          )
            continue;
          if (g[v] + 1 < g[next]) {
            g[next] = g[v] + 1;
            parent[next] = v;
            visited.delete(next);
            if (!open.includes(next)) open.push(next);
          }
        }
      }
      const path = new Set<number>();
      if (Number.isFinite(g[35])) for (let p = 35; p !== -1; p = parent[p]) path.add(p);
      return {
        trace: { frontier, visits, solution: [...path].reverse() },
        matrix: Array.from({ length: n }, (_, r) =>
          Array.from({ length: n }, (_, c) =>
            walls.has(r * n + c) ? -1 : path.has(r * n + c) ? 2 : visited.has(r * n + c) ? 1 : 0,
          ),
        ),
        stats: [
          stat('路径长度', 'Path length', Number.isFinite(g[35]) ? g[35] : 'unreachable'),
          stat('扩展状态', 'Expanded states', visited.size),
        ],
        note: note(
          '灰色 -1 是障碍，2 是路径。权重为 0 等价于一致代价搜索；权重为 1 使用可采纳曼哈顿距离；大于 1 不保证最优。',
          '−1 denotes walls and 2 the path. Weight 0 gives uniform-cost search; weight 1 uses admissible Manhattan distance; larger weights need not be optimal.',
        ),
      };
    }
    case 'minimax': {
      const leaves = [a, 5, 6, 9, 1, 2, 0, -1];
      const visits: number[] = [];
      let visited = 0,
        pruned = 0;
      const recurse = (
        lo: number,
        hi: number,
        maximizing: boolean,
        alpha: number,
        beta: number,
      ): number => {
        if (hi - lo === 1) {
          visited++;
          visits.push(lo);
          return leaves[lo];
        }
        const mid = (lo + hi) / 2,
          branches =
            b > 0
              ? [
                  [mid, hi],
                  [lo, mid],
                ]
              : [
                  [lo, mid],
                  [mid, hi],
                ];
        let value = maximizing ? -Infinity : Infinity;
        for (let k = 0; k < 2; k++) {
          const [l, h] = branches[k];
          const child = recurse(l, h, !maximizing, alpha, beta);
          value = maximizing ? Math.max(value, child) : Math.min(value, child);
          if (maximizing) alpha = Math.max(alpha, value);
          else beta = Math.min(beta, value);
          if (beta <= alpha) {
            if (k === 0) pruned += branches[1][1] - branches[1][0];
            break;
          }
        }
        return value;
      };
      const value = recurse(0, 8, true, -Infinity, Infinity);
      return {
        matrix: [leaves],
        trace: { visits },
        stats: [
          stat('根节点价值', 'Root value', value),
          stat('访问叶节点', 'Visited leaves', visited),
          stat('剪去叶节点', 'Pruned leaves', pruned),
        ],
        note: note(
          '三层交替 MAX/MIN 的二叉树。反转遍历顺序可能改变剪枝数量，但不会改变根节点的 minimax 值。',
          'A depth-three binary tree alternates MAX/MIN. Reversing traversal may change pruning, but not the root minimax value.',
        ),
      };
    }
    case 'resolution': {
      let clauses: number[][] =
        Math.round(a) === 1
          ? [[-1, 2], [1], [-2]]
          : Math.round(a) === 2
            ? [
                [1, 2],
                [-1, 2],
                [1, -2],
                [-1, -2],
              ]
            : [[-1, 2], [1]];
      const steps = clauses.map((c) => JSON.stringify(c));
      const known = new Set(steps);
      const links: [number, number, number][] = [];
      let empty = false;
      for (let round = 0; round < Math.round(b) && !empty; round++) {
        const additions: number[][] = [];
        for (let i = 0; i < clauses.length && !empty; i++)
          for (let j = i + 1; j < clauses.length && !empty; j++)
            for (const lit of clauses[i])
              if (clauses[j].includes(-lit)) {
                const res = [
                  ...new Set([
                    ...clauses[i].filter((v) => v !== lit),
                    ...clauses[j].filter((v) => v !== -lit),
                  ]),
                ].sort((x, y) => x - y);
                if (res.some((v) => res.includes(-v))) continue;
                const key = JSON.stringify(res);
                if (!known.has(key)) {
                  known.add(key);
                  additions.push(res);
                  links.push([i, j, lit]);
                  steps.push(
                    `${JSON.stringify(clauses[i])} + ${JSON.stringify(clauses[j])} → ${key}`,
                  );
                  if (!res.length) {
                    empty = true;
                    break;
                  }
                }
              }
        if (!additions.length) break;
        clauses = [...clauses, ...additions];
      }
      return {
        steps,
        trace: { links, left: clauses },
        stats: [
          stat('得到空子句', 'Empty clause derived', empty ? 'yes' : 'no'),
          stat('子句数量', 'Clauses', clauses.length),
        ],
        note: note(
          '用 1 表示 A，2 表示 B，负号表示否定。推出空子句就证明了矛盾。若还没有推出，可能需要更多轮。',
          'The trace uses 1 for A and 2 for B. A minus sign means negation. An empty clause proves a contradiction. If none appears, the round limit may be too low.',
        ),
      };
    }
    case 'constraints': {
      const domains = [[Math.round(a)], [1, 2, 3].filter((v) => v !== Math.round(b)), [1, 2, 3]];
      const changes = [domains.map((d) => [...d])];
      let changed = true;
      while (changed) {
        changed = false;
        for (let i = 0; i < 3; i++)
          for (let j = 0; j < 3; j++)
            if (i !== j) {
              const next = domains[i].filter((x) => domains[j].some((y) => x !== y));
              if (next.length !== domains[i].length) {
                domains[i] = next;
                changes.push(domains.map((d) => [...d]));
                changed = true;
              }
            }
      }
      return {
        trace: { domains: changes },
        matrix: domains.map((d) => [1, 2, 3].map((v) => Number(d.includes(v)))),
        rowLabels: ['X', 'Y', 'Z'],
        columnLabels: ['1', '2', '3'],
        stats: [
          stat(
            '候选值总数',
            'Total domain size',
            domains.reduce((s, d) => s + d.length, 0),
          ),
          stat('发现矛盾', 'Contradiction detected', domains.some((d) => !d.length) ? 'yes' : 'no'),
        ],
        note: note(
          'X、Y、Z 两两不等。1 表示该值仍在域中。弧一致性会删除没有邻居支持的值，但一般不保证已找到完整解。',
          'X, Y, and Z are pairwise unequal. A 1 means the value remains possible. Arc consistency removes unsupported values but does not generally produce a complete solution.',
        ),
      };
    }
    case 'knn': {
      const data = samplePoints().filter((p) => p.group !== 1),
        query = { x: a, y: 0.7 };
      const nearest = [...data]
        .sort((p, q) => squared(p, query) - squared(q, query))
        .slice(0, Math.round(b));
      const votes = nearest.filter((p) => p.group === 0).length,
        prediction = votes >= nearest.length / 2 ? 0 : 2;
      return {
        points: [...data, { ...query, group: 3, label: 'query' }],
        stats: [
          stat('预测类别', 'Predicted class', prediction),
          stat('类别 0 票数', 'Votes for class 0', votes),
          stat('类别 2 票数', 'Votes for class 2', nearest.length - votes),
        ],
        note: note(
          '采用欧氏距离与多数投票，查询点的 y 固定为 0.7。特征量纲会影响距离，因此实际应用通常需要在训练集上拟合缩放。',
          'Euclidean distance and majority voting; the query y is fixed at 0.7. Feature scales affect distances, so fit scaling on training data in practical applications.',
        ),
      };
    }
    case 'kmeans': {
      const points = samplePoints(),
        k = Math.round(a);
      let centers: Point[] = Array.from({ length: k }, (_, i) => ({
        ...points[(i * 11) % points.length],
      }));
      let before = centers,
        assignment: number[] = [];
      let assignments: number[] = [];
      for (let iter = 0; iter < Math.round(b); iter++) {
        assignments = points.map((p) =>
          centers.reduce((best, c, i) => (squared(p, c) < squared(p, centers[best]) ? i : best), 0),
        );
        assignment = assignments;
        before = centers;
        centers = centers.map((c, i) => {
          const ps = points.filter((_, j) => assignments[j] === i);
          return ps.length
            ? {
                x: ps.reduce((s, p) => s + p.x, 0) / ps.length,
                y: ps.reduce((s, p) => s + p.y, 0) / ps.length,
              }
            : c;
        });
      }
      assignments = points.map((p) =>
        centers.reduce((best, c, i) => (squared(p, c) < squared(p, centers[best]) ? i : best), 0),
      );
      return {
        points: [
          ...points.map((p, i) => ({ ...p, group: assignments[i] })),
          ...centers.map((p, i) => ({ ...p, group: i, label: `C${i}` })),
        ],
        trace: { before, assignment },
        stats: [
          stat(
            '簇内平方和',
            'Within-cluster sum of squares',
            points.reduce((s, p, i) => s + squared(p, centers[assignments[i]]), 0),
          ),
          stat('迭代次数', 'Iterations', b),
        ],
        note: note(
          '初始化与数据固定。每轮先按最近中心分配，再更新均值；空簇保留旧中心。增加 k 通常降低平方和，但不等于发现了更好的类别。',
          'Data and initialization are fixed. Assign to the nearest center, then update means; empty clusters keep their previous center. Lower inertia with more clusters does not establish better categories.',
        ),
      };
    }
    case 'decision-tree': {
      const labels = Array.from({ length: 10 }, (_, i) => Number(i > 4)).map((v, i) =>
        i === Math.round(b) ? 1 - v : v,
      );
      const left = labels.filter((_, i) => i <= a),
        right = labels.filter((_, i) => i > a),
        after = (left.length / 10) * gini(left) + (right.length / 10) * gini(right);
      return {
        points: labels.map((y, x) => ({ x, y, group: y })),
        line: [
          { x: a, y: -0.2 },
          { x: a, y: 1.2 },
        ],
        stats: [
          stat('分裂前 Gini', 'Gini before split', gini(labels)),
          stat('加权分裂后 Gini', 'Weighted Gini after split', after),
          stat('不纯度下降', 'Impurity reduction', gini(labels) - after),
        ],
        note: note(
          '一维二分类示例。需要按子节点样本数加权，而不是直接平均两个 Gini。翻转单个标签可以观察异常样本的影响。',
          'One-dimensional binary classification. Weight child impurity by sample count, not an unweighted average. Flip one label to inspect sensitivity to an unusual observation.',
        ),
      };
    }
    case 'svm': {
      const points = samplePoints()
        .filter((p) => p.group !== 1)
        .map((p) => ({ ...p, group: p.group === 0 ? 0 : 1 }));
      const norm = Math.sqrt(1 + a * a),
        hinge = points.reduce(
          (s, p) => s + Math.max(0, 1 - (p.group === 0 ? -1 : 1) * (p.x + a * p.y + b)),
          0,
        );
      const line =
        Math.abs(a) > 0.02
          ? [
              { x: -3, y: (3 - b) / a },
              { x: 3, y: (-3 - b) / a },
            ]
          : [
              { x: -b, y: -3 },
              { x: -b, y: 3 },
            ];
      return {
        points,
        line,
        stats: [
          stat('几何间隔总宽', 'Total margin width', 2 / norm),
          stat('铰链损失总和', 'Total hinge loss', hinge),
          stat('软间隔目标 C=1', 'Soft-margin objective C=1', 0.5 * norm * norm + hinge),
        ],
        note: note(
          String.raw`你来选分界线，程序计算软间隔目标。这里 $C=1$，所以每个点的铰链损失都全额计入，加上 $\lVert w\rVert^2/2$。模型没有自动拟合。`,
          String.raw`You choose the boundary. The program evaluates the soft-margin objective at that line. With $C=1$, each hinge loss contributes in full, plus a single penalty $\lVert w\rVert^2/2$ for the weights. There is no automatic fit.`,
        ),
      };
    }
    case 'backprop': {
      const pred = Math.tanh(a * b),
        loss = 0.5 * (pred - 1) ** 2,
        gradient = (pred - 1) * (1 - pred * pred) * b,
        f = (w: number) => 0.5 * (Math.tanh(w * b) - 1) ** 2,
        h = 1e-5,
        numeric = (f(a + h) - f(a - h)) / (2 * h);
      return {
        line: Array.from({ length: 81 }, (_, i) => ({ x: i / 10 - 4, y: f(i / 10 - 4) })),
        points: [{ x: a, y: loss, group: 1 }],
        stats: [
          stat('损失', 'Loss', loss),
          stat('解析梯度', 'Analytical gradient', gradient),
          stat('有限差分误差', 'Finite-difference error', Math.abs(gradient - numeric)),
        ],
        note: note(
          String.raw`目标是 1。先计算 $\hat y=\tanh(wx)$，再计算 $L=(\hat y-1)^2/2$。把斜率沿这两步传回去，就得到上方三个因子的乘积。`,
          String.raw`The target is 1. First compute $\hat y=\tanh(wx)$, then $L=(\hat y-1)^2/2$. Following the slopes back through those two operations gives the three factors above.`,
        ),
      };
    }
    case 'convolution': {
      const kernels = [
          [
            [1, 0, -1],
            [1, 0, -1],
            [1, 0, -1],
          ],
          Array.from({ length: 3 }, () => [1 / 9, 1 / 9, 1 / 9]),
          [
            [0, -1, 0],
            [-1, 5, -1],
            [0, -1, 0],
          ],
        ],
        kernel = kernels[Math.round(a)],
        input = Array.from({ length: 5 }, (_, r) =>
          Array.from({ length: 5 }, (_, c) => (r === 2 && c === 2 ? b : c < 2 ? 1 : 0)),
        );
      const out = Array.from({ length: 3 }, (_, r) =>
        Array.from({ length: 3 }, (_, c) =>
          kernel.reduce(
            (s, row, kr) => s + row.reduce((t, v, kc) => t + v * input[r + kr][c + kc], 0),
            0,
          ),
        ),
      );
      return {
        trace: { input, kernel },
        matrix: out,
        steps: [`Input: ${JSON.stringify(input)}`, `Kernel: ${JSON.stringify(kernel)}`],
        stats: [
          stat('输出高度', 'Output height', 3),
          stat('输出宽度', 'Output width', 3),
          stat('参数数量（无偏置）', 'Parameters (no bias)', 9),
        ],
        note: note(
          String.raw`输入为 $5\times 5$，核为 $3\times 3$，步幅为 1，边界不填充。核按原方向滑动，做的是互相关。三个核分别用于找边缘、求均值和锐化。`,
          String.raw`Slide the $3\times 3$ kernel over a $5\times 5$ input, one cell at a time with no padding. Keeping the kernel in its original orientation gives cross-correlation. The three kernels detect edges, average and sharpen.`,
        ),
      };
    }
    case 'rnn': {
      const xs = [1, 0, -1, 1, 0, -1, 0, 1];
      let h = 0;
      const line = xs.map((x, i) => {
        h = Math.tanh(b * x + a * h);
        return { x: i, y: h };
      });
      return {
        line,
        points: xs.map((x, i) => ({ x: i, y: x * b, group: 1 })),
        stats: [stat('最终状态', 'Final state', h), stat('时间步', 'Time steps', xs.length)],
        note: note(
          String.raw`初始状态 $h_0=0$。黄点画的是缩放后的输入 $bx_t$，线画的是隐藏状态 $h_t$。每步都用同一对权重。`,
          String.raw`Start with $h_0=0$. The amber dots show the scaled inputs $bx_t$. The line follows the hidden state $h_t$. Every step uses the same two weights.`,
        ),
      };
    }
    case 'attention': {
      const q = [
          [1, 0],
          [0, 1],
          [1, 1],
        ],
        weights = q.map((v) =>
          softmax(
            q.map((k) => (v[0] * k[0] + v[1] * k[1]) / Math.sqrt(2)),
            a,
          ),
        );
      const row = weights[Math.round(b)],
        out = [row[0] + row[2], row[1] + row[2]];
      return {
        trace: { output: weights.map((row) => [row[0] + row[2], row[1] + row[2]]) },
        matrix: weights,
        rowLabels: ['The', 'cat', 'sat'],
        columnLabels: ['The', 'cat', 'sat'],
        stats: [
          stat(
            '所选行权重和',
            'Selected row sum',
            row.reduce((s, v) => s + v, 0),
          ),
          stat('输出分量 1', 'Output component 1', out[0]),
          stat('输出分量 2', 'Output component 2', out[1]),
        ],
        note: note(
          String.raw`这里用同一组向量作查询、键和值，$Q=K=V$。三行依次是 $(1,0)$、$(0,1)$、$(1,1)$。没有因果掩码，三个位置都能互相看见。向量由我们指定，无需预训练模型。`,
          String.raw`We use the same vectors as queries, keys and values, so $Q=K=V$. Their rows are $(1,0)$, $(0,1)$ and $(1,1)$. All positions are visible without a causal mask. We specify these vectors directly, without a pretrained model.`,
        ),
      };
    }
    case 'bpe': {
      const texts = [
        'low low low lower lowest',
        'play played player playing',
        'cat cats cat catch',
      ];
      let words = texts[Math.round(b)].split(' ').map((w) => [...w, '</w>']);
      const steps: string[] = [];
      const initial = words;
      const stages = [words];
      const history: { pair: string[]; count: number }[][] = [];
      for (let iter = 0; iter < Math.round(a); iter++) {
        const pairs = new Map<string, number>();
        for (const w of words)
          for (let i = 0; i < w.length - 1; i++) {
            const key = JSON.stringify([w[i], w[i + 1]]);
            pairs.set(key, (pairs.get(key) ?? 0) + 1);
          }
        const ordered = [...pairs].sort((x, y) => y[1] - x[1] || x[0].localeCompare(y[0], 'en'));
        const best = ordered[0];
        history.push(ordered.map(([key, count]) => ({ pair: JSON.parse(key), count })));
        if (!best) break;
        const [left, right] = JSON.parse(best[0]) as string[];
        words = words.map((w) => {
          const out: string[] = [];
          for (let i = 0; i < w.length; i++) {
            if (w[i] === left && w[i + 1] === right) {
              out.push(left + right);
              i++;
            } else out.push(w[i]);
          }
          return out;
        });
        stages.push(words);
        steps.push(`${left} + ${right} → ${left + right} (${best[1]})`);
      }
      return {
        trace: { initial, pairs: history, words: stages },
        steps: [...steps, ...words.map((w) => w.join(' | '))],
        stats: [
          stat(
            '最终词元数量',
            'Final token count',
            words.reduce((s, w) => s + w.length, 0),
          ),
          stat('合并次数', 'Merges performed', steps.length),
        ],
        note: note(
          '教学版从字符与词尾标记开始，每轮合并最频繁相邻对。真实 byte-level BPE 还涉及字节编码、预分词与特殊词元。',
          'This teaching version starts with characters and end-of-word markers, merging the most frequent adjacent pair. Real byte-level BPE also involves byte encoding, pre-tokenization, and special tokens.',
        ),
      };
    }
    case 'sampling': {
      const logits = [4, 3, 1, 0, -1, -2],
        k = Math.round(b),
        ps = softmax(logits.slice(0, k), a);
      const matrix = [logits.map((_, i) => ps[i] ?? 0)];
      return {
        matrix,
        columnLabels: ['A', 'B', 'C', 'D', 'E', 'F'],
        stats: [
          stat(
            '熵（自然对数）',
            'Entropy (nats)',
            -ps.reduce((s, p) => s + (p > 0 ? p * Math.log(p) : 0), 0),
          ),
          stat('最大词元概率', 'Most likely token probability', ps[0]),
        ],
        note: note(
          String.raw`固定原始分数 $(4,3,1,0,-1,-2)$。先保留前 $k$ 个，再按温度归一化。概率由公式直接算出，抽样频率会有随机波动。`,
          String.raw`Start with fixed logits $(4,3,1,0,-1,-2)$. Keep the top $k$ and normalize using the temperature. The formula gives the probabilities directly. Frequencies from samples would fluctuate.`,
        ),
      };
    }
    case 'diffusion': {
      const r = seeded(Math.round(b)),
        alpha = a,
        variance = 0.2 * alpha + 1 - alpha,
        root = Math.sqrt(alpha);
      const noisy: Point[] = [],
        denoised: Point[] = [],
        before: Point[] = [];
      for (let i = 0; i < 90; i++) {
        const mu = i % 2 ? -2 : 2,
          x0 = { x: mu + Math.sqrt(0.2) * normal(r), y: Math.sqrt(0.2) * normal(r) },
          x = {
            x: root * x0.x + Math.sqrt(1 - alpha) * normal(r),
            y: root * x0.y + Math.sqrt(1 - alpha) * normal(r),
          };
        const ws = softmax([
          -((x.x + 2 * root) ** 2 + x.y * x.y) / (2 * variance),
          -((x.x - 2 * root) ** 2 + x.y * x.y) / (2 * variance),
        ]);
        const scoreX =
            (ws[0] * (-2 * root - x.x)) / variance + (ws[1] * (2 * root - x.x)) / variance,
          scoreY = -x.y / variance;
        before.push(x0);
        noisy.push({ ...x, group: 0 });
        denoised.push({
          x: (x.x + (1 - alpha) * scoreX) / root,
          y: (x.y + (1 - alpha) * scoreY) / root,
          group: 1,
        });
      }
      return {
        trace: { before },
        points: [...noisy, ...denoised],
        stats: [
          stat('保留信号比例', 'Signal fraction', alpha),
          stat('噪声标准差', 'Noise standard deviation', Math.sqrt(1 - alpha)),
        ],
        note: note(
          String.raw`两团云出现的先验概率相同，水平中心分别为 $-2$ 和 $2$，两轴方差均为 $0.2$。蓝点是加噪观测。$w_-$ 与 $w_+$ 是给定观测后属于两团云的概率。绿点是干净位置的条件均值，可能偏离原点。这只演示一次估计。`,
          String.raw`Both clouds are equally likely, with horizontal centres $-2$ and $2$ and variance $0.2$ along each axis. The blue point is the noisy observation. The probabilities of the two clouds given that point are $w_-$ and $w_+$. The green estimate is a conditional mean and can miss the original. This shows one estimate in isolation.`,
        ),
      };
    }
    case 'embeddings': {
      const angles = [0, 35, 85, 155, 215, 275],
        v = (d: number) => ({ x: Math.cos((d * Math.PI) / 180), y: Math.sin((d * Math.PI) / 180) }),
        query = v(a),
        ranked = angles
          .map((angle, i) => ({ ...v(angle), i, score: Math.cos(((angle - a) * Math.PI) / 180) }))
          .sort((x, y) => y.score - x.score);
      return {
        points: [
          ...ranked.map((p, i) => ({ ...p, group: i < Math.round(b) ? 1 : 0, label: `v${p.i}` })),
          { ...query, group: 3, label: 'query' },
        ],
        steps: ranked.slice(0, Math.round(b)).map((p) => `v${p.i}: ${p.score.toFixed(4)}`),
        stats: [stat('最高余弦相似度', 'Highest cosine similarity', ranked[0].score)],
        note: note(
          '所有向量长度为 1，因此内积等于余弦相似度。本实验只展示几何近邻，不声称这些二维点具有语言语义。',
          'All vectors are unit length, so their dot product equals cosine similarity. This demonstrates geometric neighbors, not semantic meanings of two-dimensional points.',
        ),
      };
    }
    case 'bandits': {
      const probabilities = [0.2, 0.4, 0.7],
        r = seeded(42),
        counts = [0, 0, 0],
        values = [0, 0, 0];
      let reward = 0,
        regret = 0;
      const line: Point[] = [];
      const pulls: { arm: number; reward: number; estimate: number }[] = [];
      for (let t = 0; t < Math.round(b); t++) {
        const arm =
          t < 3
            ? t
            : r() < a
              ? Math.floor(r() * 3)
              : values.reduce((best, v, i) => (v > values[best] ? i : best), 0);
        const outcome = Number(r() < probabilities[arm]);
        counts[arm]++;
        values[arm] += (outcome - values[arm]) / counts[arm];
        pulls.push({ arm, reward: outcome, estimate: values[arm] });
        reward += outcome;
        regret += 0.7 - probabilities[arm];
        line.push({ x: t + 1, y: regret });
      }
      return {
        line,
        trace: { pulls },
        matrix: [counts, values],
        rowLabels: ['Pulls', 'Mean reward'],
        columnLabels: ['p=.2', 'p=.4', 'p=.7'],
        stats: [
          stat('累计奖励', 'Cumulative reward', reward),
          stat('伪遗憾', 'Pseudo-regret', regret),
        ],
        note: note(
          String.raw`每个臂先试一次，再用 $\epsilon$ 贪心策略和观测均值选臂。曲线累加伪遗憾，每步比较最优臂与所选臂的真实成功率。这里已知真实成功率，实际决策中通常只能观察回报。`,
          String.raw`After trying each arm once, the $\epsilon$-greedy policy uses observed averages. The curve adds up gaps in true success probabilities between the best and the chosen arm. This is pseudo-regret. We know those probabilities in this simulation. A learner typically sees only rewards.`,
        ),
      };
    }
    case 'qlearning': {
      const q = Array.from({ length: 16 }, () => [0, 0, 0, 0]),
        r = seeded(27);
      let success = 0;
      let qUpdate: NonNullable<LabResult['trace']>['qUpdate'];
      const next = (s: number, action: number) => {
        const row = Math.floor(s / 4),
          col = s % 4;
        return action === 0
          ? Math.max(0, row - 1) * 4 + col
          : action === 1
            ? row * 4 + Math.min(3, col + 1)
            : action === 2
              ? Math.min(3, row + 1) * 4 + col
              : row * 4 + Math.max(0, col - 1);
      };
      for (let episode = 0; episode < Math.round(a); episode++) {
        let s = 0;
        for (let t = 0; t < 100; t++) {
          const action =
            r() < b
              ? Math.floor(r() * 4)
              : q[s].reduce((best, v, i) => (v > q[s][best] ? i : best), 0);
          const ns = next(s, action),
            terminal = ns === 15,
            reward = terminal ? 1 : -0.01,
            target = reward + (terminal ? 0 : 0.95 * Math.max(...q[ns]));
          const old = q[s][action];
          const future = terminal ? 0 : Math.max(...q[ns]);
          q[s][action] += 0.3 * (target - q[s][action]);
          if (s === 0)
            qUpdate = { from: s, action, to: ns, reward, old, future, target, value: q[s][action] };
          s = ns;
          if (terminal) {
            success++;
            break;
          }
        }
      }
      return {
        trace: { directions: q, qUpdate },
        matrix: Array.from({ length: 4 }, (_, i) =>
          Array.from({ length: 4 }, (_, j) => Math.max(...q[i * 4 + j])),
        ),
        stats: [
          stat('到达目标回合数', 'Episodes reaching goal', success),
          stat('起点最大 Q', 'Maximum Q at start', Math.max(...q[0])),
        ],
        note: note(
          String.raw`在 $4\times 4$ 网格中从左上走到右下。到达终点得 1 分，其余每步得 $-0.01$ 分。取 $\alpha=0.3$，$\gamma=0.95$，到终点后未来价值为零。每回合最多 100 步，种子固定。`,
          String.raw`Cross a $4\times 4$ grid from the top left to the bottom right. Reaching the goal pays 1. Other moves pay $-0.01$. We use $\alpha=0.3$ and $\gamma=0.95$. Future value is zero at the goal. Episodes stop after at most 100 moves and the seed is fixed.`,
        ),
      };
    }
    case 'causal': {
      const observed = 2 + b * (2 * a - 1);
      return {
        matrix: [
          [a, 1 - a],
          [1 - a, a],
        ],
        rowLabels: ['C=0', 'C=1'],
        columnLabels: ['T=0', 'T=1'],
        stats: [
          stat('未经调整的均值差', 'Unadjusted mean difference', observed),
          stat('调整后平均处理效应', 'Adjusted average treatment effect', 2),
        ],
        note: note(
          String.raw`设 $P(C=1)=0.5$，$Y=2T+bC$。当 $C=1$ 时干预概率为 $a$，当 $C=0$ 时为 $1-a$。在各层内比较，$bC$ 项相消，得到真实效果 2。`,
          String.raw`Set $P(C=1)=0.5$ and $Y=2T+bC$. Treatment probability is $a$ when $C=1$ and $1-a$ when $C=0$. Within each group the $bC$ terms cancel. The true effect is 2.`,
        ),
      };
    }
    case 'retrieval': {
      const scores = [0.95, 0.9, 0.8, 0.7, 0.65, 0.5, 0.4, 0.3, 0.2, 0.1],
        labels = [1, 0, 1, 1, 0, 0, 1, 0, 1, 0],
        selected = scores
          .map((s, i) => ({ s, i }))
          .filter((x) => x.s >= a)
          .slice(0, Math.round(b)),
        tp = selected.reduce((s, p) => s + labels[p.i], 0),
        precision = selected.length ? tp / selected.length : 0,
        recall = tp / 5;
      return {
        matrix: [scores, labels, scores.map((_, i) => Number(selected.some((p) => p.i === i)))],
        rowLabels: ['Score', 'Relevant', 'Returned'],
        stats: [
          stat('精确率', 'Precision', precision),
          stat('召回率', 'Recall', recall),
          stat(
            'F1',
            'F1',
            precision + recall ? (2 * precision * recall) / (precision + recall) : 0,
          ),
        ],
        note: note(
          String.raw`文档中有 5 条相关。先按分数阈值过滤，再取前 $k$ 条。若一条也没有返回，这里把精确率记为零。比较系统前先确认采用的约定。`,
          String.raw`Five documents are relevant. Filter by score, then keep up to $k$. We record precision as zero when nothing comes back. Check the convention before comparing systems.`,
        ),
      };
    }
    default:
      throw Error(`Unknown lab: ${id}`);
  }
}
