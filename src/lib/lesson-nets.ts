/** Models small enough to follow by hand, for the learning and network lessons. */
import { days } from './one-knob';

export const line = {
  guess: (w: number, b: number, temp: number) => w * temp + b,
  squares: (w: number, b: number) =>
    days.reduce((sum, d) => sum + (w * d.temp + b - d.cups) ** 2, 0) / days.length,
};
/** One knob, squared loss: cups = w × temperature. */
export const oneWeight = {
  loss: (w: number) => line.squares(w, 0),
  slope: (w: number) =>
    days.reduce((sum, d) => sum + 2 * (w * d.temp - d.cups) * d.temp, 0) / days.length,
};
export const sigmoid = (x: number) => 1 / (1 + Math.exp(-x));
export const relu = (x: number) => Math.max(0, x);
export function softmax(scores: readonly number[], temperature = 1) {
  const top = Math.max(...scores);
  const raised = scores.map((s) => Math.exp((s - top) / temperature));
  const total = raised.reduce((a, b) => a + b, 0);
  return raised.map((r) => r / total);
}

/** Least-squares polynomial on x scaled to −1…1, by normal equations with pivoting. */
export function fitCurve(points: readonly (readonly [number, number])[], degree: number) {
  const n = degree + 1;
  const rows = Array.from({ length: n }, (_, i) => [
    ...Array.from({ length: n }, (_, j) => points.reduce((s, [x]) => s + x ** (i + j), 0)),
    points.reduce((s, [x, y]) => s + y * x ** i, 0),
  ]);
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
  const weights = rows.map((row, i) => row[n]! / row[i]!);
  return (x: number) => weights.reduce((sum, w, i) => sum + w * x ** i, 0);
}
/** Days for the overfitting lesson: a straight trend plus the noise of real life. */
export const bendy = {
  train: [
    [8, 30],
    [12, 33],
    [16, 54],
    [20, 57],
    [24, 79],
    [28, 80],
    [32, 99],
  ],
  test: [
    [10, 29],
    [14, 45],
    [18, 52],
    [22, 69],
    [26, 76],
    [30, 93],
  ],
} as const;
const scaled = (temp: number) => (temp - 20) / 12;
export function bendyFit(degree: number) {
  const fit = fitCurve(
    bendy.train.map(([t, c]) => [scaled(t), c] as const),
    degree,
  );
  const f = (temp: number) => fit(scaled(temp));
  const miss = (set: readonly (readonly [number, number])[]) =>
    set.reduce((sum, [t, c]) => sum + Math.abs(f(t) - c), 0) / set.length;
  return { f, train: miss(bendy.train), test: miss(bendy.test) };
}

/** XOR solved by two hidden neurons, as in the lesson. */
export function xorNet(a: number, b: number) {
  const h1 = relu(a + b);
  const h2 = relu(a + b - 1);
  return { h1, h2, out: h1 - 2 * h2 };
}

/** x → ×w1 → ×w2 → squared miss, with every slope from the end backwards. */
export function backprop(x: number, w1: number, w2: number, target: number) {
  const h = x * w1;
  const out = h * w2;
  const dOut = 2 * (out - target);
  return {
    h,
    out,
    loss: (out - target) ** 2,
    dOut,
    dW2: dOut * h,
    dH: dOut * w2,
    dW1: dOut * w2 * x,
  };
}

/** 3 × 3 window over a picture, no padding. */
export function convolve(
  picture: readonly (readonly number[])[],
  window: readonly (readonly number[])[],
) {
  const size = picture.length - window.length + 1;
  return Array.from({ length: size }, (_, r) =>
    Array.from({ length: size }, (_, c) =>
      window.reduce(
        (sum, row, i) => sum + row.reduce((s, w, j) => s + w * picture[r + i]![c + j]!, 0),
        0,
      ),
    ),
  );
}
export const maxPool = (map: readonly (readonly number[])[]) =>
  [0, 2].map((r) =>
    [0, 2].map((c) => Math.max(map[r]![c]!, map[r]![c + 1]!, map[r + 1]![c]!, map[r + 1]![c + 1]!)),
  );

export const fade = (inputs: readonly number[], keep: number) => {
  let memory = 0;
  return inputs.map((input) => (memory = keep * memory + input));
};

/** Repeatable random numbers, so every reader starts from the same network. */
export function seeded(seed: number) {
  let s = seed >>> 0;
  const next = () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  return Object.assign(next, { state: () => s });
}
export type Dot = { x: number; y: number; side: 0 | 1 };
export type Pattern = 'halves' | 'xor' | 'ring';
export const sideOf = (shape: Pattern, x: number, y: number): 0 | 1 =>
  (shape === 'halves' ? x + y > 0 : shape === 'xor' ? x * y < 0 : Math.hypot(x, y) < 0.62) ? 1 : 0;
export function dots(shape: Pattern, count = 120, seed = 7): Dot[] {
  const random = seeded(seed);
  return Array.from({ length: count }, () => {
    const x = random() * 2 - 1;
    const y = random() * 2 - 1;
    return { x, y, side: sideOf(shape, x, y) };
  });
}
/** One hidden ReLU layer and a sigmoid output, trained with plain gradient descent. */
export function makeNet(hidden: number, seed = 3) {
  const random = seeded(seed);
  const r = () => random() * 2 - 1;
  return {
    w: Array.from({ length: hidden }, () => [r() * 1.5, r() * 1.5, r() * 0.5]),
    v: Array.from({ length: hidden }, () => r()),
    b: 0,
  };
}
export type Net = ReturnType<typeof makeNet>;
export function runNet(net: Net, x: number, y: number) {
  const h = net.w.map((w) => relu(w[0]! * x + w[1]! * y + w[2]!));
  return { h, out: sigmoid(h.reduce((s, value, i) => s + value * net.v[i]!, net.b)) };
}
export function netLoss(net: Net, data: readonly Dot[]) {
  return (
    data.reduce((sum, d) => {
      const p = Math.min(1 - 1e-9, Math.max(1e-9, runNet(net, d.x, d.y).out));
      return sum - Math.log(d.side ? p : 1 - p);
    }, 0) / data.length
  );
}
/** One step: predict, slopes, move. Returns a new network. */
export function trainStep(net: Net, data: readonly Dot[], rate: number): Net {
  const dw = net.w.map(() => [0, 0, 0]);
  const dv = net.v.map(() => 0);
  let db = 0;
  for (const d of data) {
    const { h, out } = runNet(net, d.x, d.y);
    const miss = (out - d.side) / data.length;
    db += miss;
    h.forEach((value, i) => {
      dv[i]! += miss * value;
      if (value <= 0) return;
      const back = miss * net.v[i]!;
      dw[i]![0]! += back * d.x;
      dw[i]![1]! += back * d.y;
      dw[i]![2]! += back;
    });
  }
  return {
    w: net.w.map((row, i) => row.map((value, j) => value - rate * dw[i]![j]!)),
    v: net.v.map((value, i) => value - rate * dv[i]!),
    b: net.b - rate * db,
  };
}
