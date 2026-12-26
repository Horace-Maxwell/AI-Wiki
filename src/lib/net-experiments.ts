import { relu, backprop, runNet, type Dot, type Net } from './lesson-nets';
import type { Pair } from './lesson-math';

export type Piece = { height: number; from: number };
export const tent: Piece[] = [
  { height: 1, from: 1 },
  { height: -2, from: 3 },
  { height: 0, from: 5 },
];

export function hingeRow(pieces: readonly Piece[], x: number, bend: boolean) {
  const cells = pieces.map(({ height, from }) => {
    const input = x - from,
      after = bend ? relu(input) : input;
    return { input, after, active: !bend || input > 0, value: height * after };
  });
  return { x, cells, sum: cells.reduce((acc, c) => acc + c.value, 0) };
}
/** All the extrema are at an endpoint or hinge, so the same exact knots
 * define the SVG paths and a readable scale for *every* input combination. */
export function hingePlot(pieces: readonly Piece[], bend: boolean) {
  const knots = [...new Set([0, ...pieces.map((p) => p.from), 6])].sort((a, b) => a - b);
  const points = knots.map((x) => hingeRow(pieces, x, bend));
  const ys = points.flatMap((p) => [p.sum, ...p.cells.map((cell) => cell.value)]);
  const low = Math.min(-1, ...ys),
    high = Math.max(3, ...ys);
  const step = [1, 2, 4, 5, 10, 15, 20].find((n) => (high - low) / n <= 7) ?? 25;
  const y: Pair = [step * Math.floor(low / step), step * Math.ceil(high / step)];
  const ticks = Array.from({ length: 1 + (y[1] - y[0]) / step }, (_, i) => y[0] + step * i);
  return { points, y, ticks };
}

/** Match the four finite differences in the backprop Python lesson.
 * Perturb one intermediate at a time. Preserve all its upstream values. */
export function gradientProbe(w1: number, w2: number, eps: number) {
  const target = 20,
    x = 2;
  const n = backprop(x, w1, w2, target);
  const evaluate = [
    (s: number) => (n.out + s - target) ** 2,
    (s: number) => ((w2 + s) * n.h - target) ** 2,
    (s: number) => (w2 * (n.h + s) - target) ** 2,
    (s: number) => (w2 * ((w1 + s) * x) - target) ** 2,
  ];
  return [n.dOut, n.dW2, n.dH, n.dW1].map((slope, i) => {
    const raised = evaluate[i]!(eps);
    return {
      name: ['out', 'w₂', 'h', 'w₁'][i]!,
      raised,
      slope,
      estimate: (raised - n.loss) / eps,
      base: n.loss,
    };
  });
}
/** Both gradients are evaluated before either weight is changed. */
export function updateBoth(w1: number, w2: number, rate: number) {
  const old = backprop(2, w1, w2, 20);
  const left = w1 - rate * old.dW1,
    right = w2 - rate * old.dW2;
  return { left, right, old, next: backprop(2, left, right, 20) };
}

export function tracePoint(net: Net, point: Dot) {
  const { h, out } = runNet(net, point.x, point.y);
  const units = net.w.map(([a, b, c], i) => ({
    x: a!,
    y: b!,
    bias: c!,
    pre: a! * point.x + b! * point.y + c!,
    hidden: h[i]!,
    weight: net.v[i]!,
    term: h[i]! * net.v[i]!,
  }));
  const logit = units.reduce((s, n) => s + n.term, net.b);
  const predicted = out > 0.5 ? 1 : 0;
  const probability = Math.max(1e-9, Math.min(1 - 1e-9, out));
  return {
    logit,
    units,
    predicted,
    correct: point.side === predicted,
    out,
    loss: -Math.log(point.side ? probability : 1 - probability),
  };
}

export function hardestPoint(net: Net, points: Dot[]) {
  let max = -Infinity,
    index = 0;
  points.forEach((p, i) => {
    const { loss } = tracePoint(net, p);
    if (loss > max) {
      max = loss;
      index = i;
    }
  });
  return index;
}
