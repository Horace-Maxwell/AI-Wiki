/** Ways of walking downhill, and ways of keeping weights small. */
import { seeded } from './lesson-nets';
import { bell } from './generate-lab';

export type Point = [number, number];
export type Land = {
  f: (p: Point) => number;
  slope: (p: Point) => Point;
  start: Point;
  reach: number;
  best: Point[];
};
export const lands: Record<'valley' | 'bend' | 'saddle' | 'bowls', Land> = {
  // Twenty times steeper one way than the other.
  valley: {
    f: ([x, y]) => 0.05 * x * x + y * y,
    slope: ([x, y]) => [0.1 * x, 2 * y],
    start: [-3.4, 1.6],
    reach: 4,
    best: [[0, 0]],
  },
  // A curved gorge, after Rosenbrock.
  bend: {
    f: ([x, y]) => 0.2 * (1 - x) ** 2 + (y - x * x) ** 2,
    slope: ([x, y]) => [-0.4 * (1 - x) - 4 * x * (y - x * x), 2 * (y - x * x)],
    start: [-1.6, 0.4],
    reach: 2.4,
    best: [[1, 1]],
  },
  // Flat in the middle, downhill to the left and right.
  saddle: {
    f: ([x, y]) => 0.5 * y * y - 0.5 * x * x + 0.08 * x ** 4,
    slope: ([x, y]) => [-x + 0.32 * x ** 3, y],
    start: [-0.02, 2.2],
    reach: 3,
    best: [
      [-1.767766953, 0],
      [1.767766953, 0],
    ],
  },
  // A shallow hollow on the way to a deep one.
  bowls: {
    f: ([x, y]) => 0.12 * x * x + 0.3 * y * y - 0.3 * Math.exp(-4 * ((x + 2) ** 2 + y * y)),
    slope: ([x, y]) => {
      const e = 2.4 * Math.exp(-4 * ((x + 2) ** 2 + y * y));
      return [0.24 * x + e * (x + 2), 0.6 * y + e * y];
    },
    start: [-3.2, 1.4],
    reach: 4,
    best: [[0, 0]],
  },
};
export type LandName = keyof typeof lands;

export const walkers = ['sgd', 'momentum', 'nesterov', 'adagrad', 'rmsprop', 'adam'] as const;
export type Walker = (typeof walkers)[number];
export const KEEP = 0.9;
export const KEEP2 = 0.999;
export const KEEP_RMS = 0.9;
export const TINY = 1e-8;
export type Step = {
  at: Point;
  slope: Point;
  /** Running memory of slopes (momentum, Adam) and of squared slopes (Adagrad, RMSProp, Adam). */
  m: Point;
  v: Point;
  move: Point;
  rate: number;
  to: Point;
};
export type Plan = 'same' | 'warm' | 'fall';
/** Learning rate at step t (0-based) of n. */
export const rateAt = (plan: Plan, rate: number, t: number, n: number) =>
  plan === 'same'
    ? rate
    : plan === 'fall'
      ? (rate * (1 + Math.cos((Math.PI * t) / n))) / 2
      : rate * Math.min(1, (t + 1) / (n * 0.1), (n - t) / (n * 0.9));
const each = (f: (i: 0 | 1) => number): Point => [f(0), f(1)];
/** Same update rules as torch.optim, one step at a time. */
export function descend(
  land: Land,
  kind: Walker,
  rate: number,
  steps: number,
  noise = 0,
  plan: Plan = 'same',
  start = land.start,
): Step[] {
  const random = seeded(11);
  let at: Point = [...start];
  let m: Point = [0, 0];
  let v: Point = [0, 0];
  const out: Step[] = [];
  for (let t = 1; t <= steps; t++) {
    const clean = land.slope(at);
    const shake = bell(random);
    const g = each((i) => clean[i] + noise * shake[i]);
    const now = rateAt(plan, rate, t - 1, steps);
    if (kind === 'momentum' || kind === 'nesterov')
      m = each((i) => (t === 1 ? 0 : KEEP * m[i]) + g[i]);
    if (kind === 'adam') m = each((i) => KEEP * m[i] + (1 - KEEP) * g[i]);
    if (kind === 'adagrad') v = each((i) => v[i] + g[i] ** 2);
    if (kind === 'rmsprop') v = each((i) => KEEP_RMS * v[i] + (1 - KEEP_RMS) * g[i] ** 2);
    if (kind === 'adam') v = each((i) => KEEP2 * v[i] + (1 - KEEP2) * g[i] ** 2);
    const move = each((i) =>
      kind === 'sgd'
        ? -now * g[i]
        : kind === 'momentum'
          ? -now * m[i]
          : kind === 'nesterov'
            ? -now * (g[i] + KEEP * m[i])
            : kind === 'adam'
              ? (-now * (m[i] / (1 - KEEP ** t))) / (Math.sqrt(v[i] / (1 - KEEP2 ** t)) + TINY)
              : (-now * g[i]) / (Math.sqrt(v[i]) + TINY),
    );
    const to = each((i) => at[i] + move[i]);
    out.push({ at, slope: g, m, v, move, rate: now, to });
    at = to;
    if (!at.every((x) => Math.abs(x) < 1e6)) break;
  }
  return out;
}

// --- Keeping weights small: a curve made of fifteen bumps, fitted to a few noisy dots. ---
export const hidden = (x: number) => Math.sin(2.6 * x) * 0.8;
export function dots(count: number, noise: number, seed: number) {
  const random = seeded(seed);
  return Array.from({ length: count }, () => {
    const x = 2 * random() - 1;
    return { x, y: hidden(x) + noise * bell(random)[0] };
  }).sort((a, b) => a.x - b.x);
}
export const BUMPS = 15;
export const middles = Array.from({ length: BUMPS }, (_, i) => -1 + (2 * i) / (BUMPS - 1));
export const bumps = (x: number) => middles.map((c) => Math.exp(-((x - c) ** 2) / (2 * 0.16 ** 2)));
export type Squeeze = 'none' | 'square' | 'absolute';
export type Fit = { w: number[]; b: number };
export const curve = (f: Fit, x: number) => bumps(x).reduce((s, v, i) => s + v * f.w[i]!, f.b);
/** Mean squared error plus strength × (sum of squares, or of absolute values), by coordinate descent. */
export function fit(
  data: readonly { x: number; y: number }[],
  kind: Squeeze,
  strength: number,
): Fit {
  const X = data.map((d) => bumps(d.x));
  const n = data.length;
  const w = Array<number>(BUMPS).fill(0);
  let b = 0;
  const left = data.map((d) => d.y);
  // A trace of squared penalty keeps the plain fit from having many equal answers.
  const square = kind === 'square' ? strength : 1e-7;
  for (let round = 0; round < 20000; round++) {
    let change = 0;
    const shift = left.reduce((a, c) => a + c, 0) / n;
    b += shift;
    for (let i = 0; i < n; i++) left[i]! -= shift;
    for (let j = 0; j < BUMPS; j++) {
      let pull = 0;
      let size = 0;
      for (let i = 0; i < n; i++) {
        pull += X[i]![j]! * (left[i]! + X[i]![j]! * w[j]!);
        size += X[i]![j]! ** 2;
      }
      pull /= n;
      size = size / n + square;
      const next =
        kind === 'absolute'
          ? (Math.sign(pull) * Math.max(0, Math.abs(pull) - strength / 2)) / size
          : pull / size;
      const d = next - w[j]!;
      if (d) for (let i = 0; i < n; i++) left[i]! -= X[i]![j]! * d;
      w[j] = next;
      change = Math.max(change, Math.abs(d));
    }
    if (change < 1e-7) break;
  }
  return { w, b };
}
export const error = (f: Fit, data: readonly { x: number; y: number }[]) =>
  data.reduce((s, d) => s + (curve(f, d.x) - d.y) ** 2, 0) / data.length;
