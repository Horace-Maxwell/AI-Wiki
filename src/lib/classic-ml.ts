/** Classical methods on two-dimensional dots, each one small enough to open up and read. */
import { seeded, sigmoid } from './lesson-nets';

export type Spot = readonly [number, number];
/** side 1 is blue, 0 is orange. Dots with `test` are kept away from training. */
export type Mark = { x: number; y: number; side: 0 | 1; test: boolean };

export const layouts = ['groups', 'moons', 'ring', 'corners'] as const;
export type Layout = (typeof layouts)[number];
export function makeMarks(layout: Layout, seed = 1, count = 90): Mark[] {
  const random = seeded(seed);
  const wobble = (size: number) =>
    size * Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
  const clip = (v: number) => Math.round(Math.max(-0.97, Math.min(0.97, v)) * 1000) / 1000;
  return Array.from({ length: count }, (_, i) => {
    const side = (i % 2) as 0 | 1;
    const turn = random() * Math.PI;
    let at: Spot;
    if (layout === 'groups') at = side ? [0.36, 0.3] : [-0.32, -0.28];
    else if (layout === 'moons')
      at = side
        ? [-0.25 + 0.55 * Math.cos(turn), -0.1 + 0.6 * Math.sin(turn)]
        : [0.25 + 0.55 * Math.cos(turn), 0.1 - 0.6 * Math.sin(turn)];
    else if (layout === 'ring') {
      const r = side ? 0.2 * random() : 0.68;
      at = [r * Math.cos(2 * turn), r * Math.sin(2 * turn)];
    } else {
      const s = random() < 0.5 ? 1 : -1;
      at = [0.45 * s, side ? -0.45 * s : 0.45 * s];
    }
    const noise = layout === 'groups' ? 0.3 : layout === 'corners' ? 0.2 : 0.12;
    return {
      x: clip(at[0] + wobble(noise)),
      y: clip(at[1] + wobble(noise)),
      side,
      test: i % 3 === 2,
    };
  });
}

// --- Logistic regression: the same objective as scikit-learn, 0.5·|w|² + C·(sum of losses). ---
export type Line = { w: [number, number]; b: number };
export function fitLine(marks: readonly Mark[], C = 1): Line {
  let v = [0, 0, 0];
  for (let round = 0; round < 100; round++) {
    const g = [v[0]!, v[1]!, 0];
    const H = [
      [1, 0, 0],
      [0, 1, 0],
      [0, 0, 1e-12],
    ];
    for (const m of marks) {
      const row = [m.x, m.y, 1];
      const p = sigmoid(v[0]! * m.x + v[1]! * m.y + v[2]!);
      for (let i = 0; i < 3; i++) {
        g[i]! += C * (p - m.side) * row[i]!;
        for (let j = 0; j < 3; j++) H[i]![j]! += C * p * (1 - p) * row[i]! * row[j]!;
      }
    }
    const step = solve(H, g);
    v = v.map((a, i) => a - step[i]!);
    if (Math.max(...step.map(Math.abs)) < 1e-10) break;
  }
  return { w: [v[0]!, v[1]!], b: v[2]! };
}
function solve(A: number[][], y: number[]) {
  const rows = A.map((row, i) => [...row, y[i]!]);
  const n = rows.length;
  for (let c = 0; c < n; c++) {
    let best = c;
    for (let r = c + 1; r < n; r++)
      if (Math.abs(rows[r]![c]!) > Math.abs(rows[best]![c]!)) best = r;
    [rows[c], rows[best]] = [rows[best]!, rows[c]!];
    for (let r = 0; r < n; r++) {
      if (r === c) continue;
      const k = rows[r]![c]! / rows[c]![c]!;
      for (let j = c; j <= n; j++) rows[r]![j]! -= k * rows[c]![j]!;
    }
  }
  return rows.map((row, i) => row[n]! / row[i]!);
}

// --- Nearest neighbours ---
export const far = (m: { x: number; y: number }, [x, y]: Spot) => Math.hypot(m.x - x, m.y - y);
export const nearest = (marks: readonly Mark[], at: Spot, k: number) =>
  [...marks].sort((a, b) => far(a, at) - far(b, at)).slice(0, k);

// --- Decision tree: CART with Gini impurity ---
export type Tree = {
  count: number;
  blue: number;
  split?: { axis: 0 | 1; cut: number; low: Tree; high: Tree };
};
export const gini = (blue: number, count: number) => {
  const p = blue / count;
  return 2 * p * (1 - p);
};
export function growTree(marks: readonly Mark[], depth: number): Tree {
  const blue = marks.filter((m) => m.side).length;
  const tree: Tree = { count: marks.length, blue };
  if (!depth || !blue || blue === marks.length) return tree;
  let best = Infinity;
  let chosen: { axis: 0 | 1; cut: number } | undefined;
  for (const axis of [0, 1] as const) {
    const of = (m: Mark) => (axis ? m.y : m.x);
    const sorted = [...marks].sort((a, b) => of(a) - of(b));
    let left = 0;
    for (let i = 1; i < sorted.length; i++) {
      left += sorted[i - 1]!.side;
      if (of(sorted[i]!) === of(sorted[i - 1]!)) continue;
      const mix = i * gini(left, i) + (sorted.length - i) * gini(blue - left, sorted.length - i);
      if (mix < best - 1e-12) {
        best = mix;
        chosen = { axis, cut: (of(sorted[i]!) + of(sorted[i - 1]!)) / 2 };
      }
    }
  }
  if (!chosen) return tree;
  const { axis, cut } = chosen;
  const low = marks.filter((m) => (axis ? m.y : m.x) <= cut);
  const high = marks.filter((m) => (axis ? m.y : m.x) > cut);
  return {
    ...tree,
    split: { axis, cut, low: growTree(low, depth - 1), high: growTree(high, depth - 1) },
  };
}
/** Every box passed on the way down, from the first question to the last box. */
export function walk(tree: Tree, at: Spot): Tree[] {
  const s = tree.split;
  return s ? [tree, ...walk(at[s.axis] <= s.cut ? s.low : s.high, at)] : [tree];
}
export const leaves = (tree: Tree): number =>
  tree.split ? leaves(tree.split.low) + leaves(tree.split.high) : 1;

// --- Support vector machine, trained by moving the worst pair of dots until none is out of line ---
export type Likeness = 'line' | 'curve';
export const GAMMA = 4;
export const alike = (kind: Likeness, a: Spot, b: Spot) =>
  kind === 'line'
    ? a[0] * b[0] + a[1] * b[1]
    : Math.exp(-GAMMA * ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2));
export type Margin = { kind: Likeness; b: number; held: { mark: Mark; pull: number }[] };
export function fitMargin(marks: readonly Mark[], kind: Likeness, C: number): Margin {
  const n = marks.length;
  const y = marks.map((m) => (m.side ? 1 : -1));
  const K = marks.map((a) => marks.map((b) => alike(kind, [a.x, a.y], [b.x, b.y])));
  const alpha = Array<number>(n).fill(0);
  const g = Array<number>(n).fill(-1);
  let high = 0;
  let low = 0;
  for (let round = 0; round < 100000; round++) {
    let i = -1;
    let j = -1;
    high = -Infinity;
    low = Infinity;
    for (let t = 0; t < n; t++) {
      const v = -y[t]! * g[t]!;
      const canRise = y[t]! > 0 ? alpha[t]! < C : alpha[t]! > 0;
      const canFall = y[t]! > 0 ? alpha[t]! > 0 : alpha[t]! < C;
      if (canRise && v > high) [high, i] = [v, t];
      if (canFall && v < low) [low, j] = [v, t];
    }
    if (i < 0 || j < 0 || high - low < 1e-6) break;
    const curve = Math.max(K[i]![i]! + K[j]![j]! - 2 * K[i]![j]!, 1e-12);
    const roomI = y[i]! > 0 ? C - alpha[i]! : alpha[i]!;
    const roomJ = y[j]! > 0 ? alpha[j]! : C - alpha[j]!;
    const move = Math.min((high - low) / curve, roomI, roomJ);
    // Land exactly on the limits, so that a dot that is let go leaves the list.
    alpha[i] = move === roomI ? (y[i]! > 0 ? C : 0) : alpha[i]! + y[i]! * move;
    alpha[j] = move === roomJ ? (y[j]! > 0 ? 0 : C) : alpha[j]! - y[j]! * move;
    for (let t = 0; t < n; t++) g[t]! += y[t]! * move * (K[t]![i]! - K[t]![j]!);
  }
  const free = marks.flatMap((_, t) => (alpha[t]! > 0 && alpha[t]! < C ? [-y[t]! * g[t]!] : []));
  return {
    kind,
    b: free.length ? free.reduce((a, v) => a + v, 0) / free.length : (high + low) / 2,
    held: marks.flatMap((mark, t) => (alpha[t]! > 0 ? [{ mark, pull: alpha[t]! * y[t]! }] : [])),
  };
}
export const marginAt = (m: Margin, at: Spot) =>
  m.held.reduce((s, h) => s + h.pull * alike(m.kind, [h.mark.x, h.mark.y], at), m.b);

// --- Checking ---
export function score(marks: readonly Mark[], guess: (at: Spot) => 0 | 1) {
  const table = { blueRight: 0, blueWrong: 0, orangeRight: 0, orangeWrong: 0 };
  for (const m of marks) {
    const g = guess([m.x, m.y]);
    table[g ? (m.side ? 'blueRight' : 'blueWrong') : m.side ? 'orangeWrong' : 'orangeRight']++;
  }
  const right = table.blueRight + table.orangeRight;
  return { ...table, right, count: marks.length };
}

// --- No colours: k-means and principal directions ---
export const closest = (centres: readonly Spot[], m: { x: number; y: number }) => {
  const d = centres.map((c) => far(m, c));
  return d.indexOf(Math.min(...d));
};
export const recentre = (
  marks: readonly Mark[],
  centres: readonly Spot[],
  group: readonly number[],
) =>
  centres.map((old, k): Spot => {
    const own = marks.filter((_, i) => group[i] === k);
    if (!own.length) return old;
    return [
      own.reduce((s, m) => s + m.x, 0) / own.length,
      own.reduce((s, m) => s + m.y, 0) / own.length,
    ];
  });
export const spread = (
  marks: readonly Mark[],
  centres: readonly Spot[],
  group: readonly number[],
) => marks.reduce((s, m, i) => s + far(m, centres[group[i]!]!) ** 2, 0);

export function principal(marks: readonly Mark[]) {
  const n = marks.length;
  const mx = marks.reduce((s, m) => s + m.x, 0) / n;
  const my = marks.reduce((s, m) => s + m.y, 0) / n;
  const sum = (f: (m: Mark) => number) => marks.reduce((s, m) => s + f(m), 0) / (n - 1);
  const xx = sum((m) => (m.x - mx) ** 2);
  const yy = sum((m) => (m.y - my) ** 2);
  const xy = sum((m) => (m.x - mx) * (m.y - my));
  const turn = Math.atan2(2 * xy, xx - yy) / 2;
  const half = Math.hypot((xx - yy) / 2, xy);
  return {
    middle: [mx, my] as Spot,
    way: [Math.cos(turn), Math.sin(turn)] as Spot,
    sizes: [(xx + yy) / 2 + half, (xx + yy) / 2 - half] as Spot,
  };
}
