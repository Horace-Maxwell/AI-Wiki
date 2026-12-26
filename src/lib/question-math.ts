import { sigmoid, softmax, bendyFit } from './lesson-nets';
import { kvBytes } from './kv-lab';
import type { ExperimentId } from '../data/experiments';

export const range = (n: number) => Array.from({ length: n }, (_, i) => i);
export const inputs = [1, 0.5];
export const weights = [
  [0.8, 0.2],
  [-0.4, 0.4],
  [0.3, 1.2],
];
export const links = [1.1, -0.7, 0.9];
export function smallNetwork(weight: number) {
  const hidden = weights.map(([a, b], i) => Math.max(0, (i === 0 ? weight : a!) + b! * 0.5));
  const logit = hidden.reduce((s, h, i) => s + h * links[i]!, 0);
  const p = sigmoid(logit),
    loss = 0.5 * (p - 1) ** 2;
  const gradient = hidden[0]! > 0 ? (p - 1) * p * (1 - p) * links[0]! : 0;
  return { hidden, logit, p, loss, gradient };
}
export function walkSlope(rate: number, n = 5) {
  const path = [-1];
  while (path.length <= n) path.push(path.at(-1)! * (1 - 2 * rate));
  return path;
}
export function shear(s: number, x = 1, y = 1) {
  return [x + s * y, y] as const;
}
export function flags(base: number) {
  // Of 1,000, 90% of matches are detected and 10% of the rest are flagged.
  const tp = 9 * base,
    fp = 100 - base;
  return { tp, fp, posterior: tp / (tp + fp) };
}
export const retrieval = [1, 0, 1, 0, 0, 1, 0];
export function retrievalAt(k: number) {
  const relevant = retrieval.slice(0, k).reduce((a, b) => a + b, 0);
  return { relevant, precision: relevant / k, recall: relevant / 3 };
}
export function edgeSignal(start: number) {
  const lum = [0, 0, 0, 1, 1, 1, 1];
  return { lum, response: 3 * (lum[start + 2]! - lum[start]!) };
}
export const wave = (f: number, t: number) => Math.cos(2 * Math.PI * f * t);
export function alias(rate: number) {
  return Math.abs(5 - Math.round(5 / rate) * rate);
}
export const shape = range(81).map((i) =>
  Math.abs(4 - (i % 9)) + Math.abs(4 - Math.floor(i / 9)) <= 3 ? 1 : -1,
);
export function noisy(power: number) {
  let s = 1327;
  const random = () => ((s = (1664525 * s + 1013904223) >>> 0) + 0.5) / 2 ** 32;
  return shape.map(
    (x) =>
      Math.sqrt(1 - power) * x +
      Math.sqrt(power) * Math.sqrt(-2 * Math.log(random())) * Math.cos(2 * Math.PI * random()),
  );
}
export const candidates = [8, 56, 85];
export const cos = (angle: number) => Math.cos((angle * Math.PI) / 180);
export function nearestAngle(angle: number) {
  const scores = candidates.map((x) => cos(x - angle));
  return { scores, which: scores.indexOf(Math.max(...scores)) };
}
export function feedback(gain: number) {
  const positions = [0];
  while (positions.length <= 8) {
    const prev = positions.at(-1)!;
    positions.push(prev + gain * (1 - prev));
  }
  return positions;
}
export const parents = ['11110000', '00001111'];
export const child = (split: number) => parents[0]!.slice(0, split) + parents[1]!.slice(split);
export const historyDemand = [12, 14, 19, 17, 23],
  actual = 20;
export const forecast = (days: number) =>
  historyDemand.slice(-days).reduce((s, v) => s + v, 0) / days;
export function mixedRate(hard: number) {
  return { a: 0.9 * 0.6 + 0.5 * 0.4, b: 0.95 * (1 - hard / 100) + (0.55 * hard) / 100 };
}
export const negatives = [
  [1, 2, 2, 3, 4, 4, 5, 6, 7, 8],
  [1, 2, 3, 4, 5, 5, 6, 7, 8, 9],
];
export function alerts(limit: number) {
  return negatives.map((set) => set.filter((v) => v >= limit).length / set.length);
}
export const attempts = (k: number) => ({ success: 1 - 0.5 ** k, expected: 2 * (1 - 0.5 ** k) });
export const capacity = (batch: number) => ({
  duration: 4 + batch,
  throughput: (1000 * batch) / (4 + batch),
});
export function velocity(beta: number) {
  const gradients = [3, 1, -1, -1, -2];
  let v = 0;
  const speeds = gradients.map((g) => (v = beta * v + g));
  return { gradients, speeds };
}
export function suppress(shift: number) {
  const intersection = Math.max(0, 12 - shift) * 8,
    union = 2 * 12 * 8 - intersection;
  const iou = intersection / union;
  return { intersection, union, iou, suppressed: iou > 0.5 };
}
export const smoothed = (k: number) => [5, 3, 0].map((x) => (x + k) / (8 + 3 * k));
export const cases = [1, 0, 1, 0, 1, 1, 0, 0, 1];
export function cut(n: number) {
  const positive = cases.slice(n - 1),
    hits = positive.reduce<number>((s, v) => s + v, 0);
  const total = cases.filter(Boolean).length;
  return {
    hits,
    falseAlarm: positive.length - hits,
    missed: total - hits,
    precision: hits / positive.length,
    recall: hits / total,
  };
}
export const questionValue = (id: ExperimentId, n: number) => {
  switch (id) {
    case 'attention':
      return softmax([0, n, 0.5, 1]);
    case 'sample':
      return softmax([2, 1, 0.5, 0], n);
    case 'fit': {
      const { train, test } = bendyFit(n);
      return [train, test];
    }
    case 'cache':
      return [8, 2, 1].map((h) => kvBytes(2 ** n, h));
    case 'budget':
      return [n, 128 / n];
    case 'logic':
      return [0, 1, 1, 2].map((total) => Number(total >= n));
    case 'fair':
      return alerts(n);
    default:
      return [n];
  }
};
