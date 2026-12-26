/** Small original examples, not the authors' measurements. */
import { softmax } from './lesson-nets';
import { range } from './question-math';

export function attentionRow(position: number, unmasked: boolean, score: number) {
  const logits = [0.5, 1, -0.5, score];
  const used = unmasked ? 4 : position + 1;
  const w = softmax(logits.slice(0, used));
  const values = [2, 4, -1, 8];
  return {
    logits,
    weights: values.map((_, i) => w[i] ?? 0),
    values,
    output: w.reduce((s, a, i) => s + a * values[i]!, 0),
  };
}

/** Stable tiled softmax for a single query. Store the running numerator, not a
 * sum of independently normalized blocks. */
export function blockRead(scores: number[], values: number[], width: number) {
  if (!Number.isInteger(width) || width < 1 || scores.length !== values.length || !scores.length)
    throw new RangeError('Invalid block');
  let max = -Infinity,
    total = 0,
    weighted = 0;
  const stages = [];
  for (let start = 0; start < scores.length; start += width) {
    const chunk = scores.slice(start, start + width);
    const next = Math.max(max, ...chunk);
    const factor = Math.exp(max - next);
    total *= factor;
    weighted *= factor;
    chunk.forEach((s, i) => {
      const v = Math.exp(s - next);
      total += v;
      weighted += v * values[start + i]!;
    });
    max = next;
    stages.push({ start, width: chunk.length, max, total, weighted, output: weighted / total });
  }
  const naive = softmax(scores).reduce((s, p, i) => s + p * values[i]!, 0);
  return { output: weighted / total, naive, stages, gap: Math.abs(weighted / total - naive) };
}
export function draftAcceptance(draft: number) {
  const q = [draft / 100, (1 - draft / 100) * 0.5, (1 - draft / 100) * 0.5];
  const p = [0.5, 0.3, 0.2];
  const common = p.map((x, i) => Math.min(x, q[i]!));
  const accept = common.reduce((a, b) => a + b, 0);
  const residual = p.map((t, i) => Math.max(0, t - q[i]!));
  const total = residual.reduce((a, b) => a + b, 0);
  const correction = residual.map((r) => (total > 0 ? r / total : 0));
  return {
    p,
    q,
    common,
    accept,
    correction,
    output: common.map((u, i) => u + (1 - accept) * correction[i]!),
  };
}
export function lowRank(rank: number) {
  const from = 512,
    to = 2048;
  return { from, to, full: from * to, adapter: rank * (from + to) };
}
export function advantage(wins: number, size = 8) {
  const mean = wins / size,
    sd = Math.sqrt(mean * (1 - mean));
  return range(size).map((i) => (sd ? (Number(i < wins) - mean) / sd : 0));
}
export const dpoLoss = (margin: number, beta = 0.2) => Math.log1p(Math.exp(-beta * margin));
export function valueUpdate(rate: number) {
  const old = 2,
    reward = 1,
    discount = 0.9,
    best = 4,
    target = reward + discount * best;
  return { old, reward, discount, best, target, next: old + rate * (target - old) };
}
export function rope(distance: number, shift: number) {
  const rotate = (a: number, b: number, i: number) => {
    const t = (i * Math.PI) / 6;
    return [a * Math.cos(t) - b * Math.sin(t), a * Math.sin(t) + b * Math.cos(t)] as const;
  };
  const q = rotate(1, 0, shift),
    k = rotate(0, 1, shift + distance);
  return { q, k, dot: q[0] * k[0] + q[1] * k[1] };
}
export function graphStep(mid: number) {
  const degrees = [2, 3, 2];
  const original = [1, mid, 0];
  const updated = original.map((_, i) =>
    original.reduce(
      (s, x, j) => (Math.abs(i - j) <= 1 ? s + x / Math.sqrt(degrees[i]! * degrees[j]!) : s),
      0,
    ),
  );
  return { original, updated };
}
export const patches = (side: number) => ({
  count: (224 / side) ** 2,
  scores: ((224 / side) ** 2 + 1) ** 2,
});
export function rankLabels(angle: number) {
  const scores = [0, 60, 120].map((d) => Math.cos(((angle - d) * Math.PI) / 180));
  return { scores, probs: softmax(scores.map((x) => 5 * x)) };
}
export function pairClip(ratio: number, adv: number) {
  const direct = ratio * adv;
  const clipped = Math.min(1.2, Math.max(0.8, ratio)) * adv;
  return { direct, clipped, min: Math.min(direct, clipped) };
}
export function scorePass(k: number, n = 10, c = 2) {
  let fail = 1;
  for (let i = 0; i < k; i++) fail *= Math.max(0, n - c - i) / (n - i);
  return 1 - fail;
}
export function adamFirst(g: number, lr = 0.03) {
  return { m: 0.1 * g, v: 0.001 * g * g, next: 1 - (lr * g) / (Math.abs(g) + 1e-8) };
}
export function trainingBudget(billions: number) {
  // A toy fixed budget using the 6ND approximation, in billion-token units.
  return { parameters: billions, tokens: 128 / billions, flops: 6 * 128 * 1e18 };
}
export function hybridCount(preceding: number, pro: boolean) {
  const short = Math.floor(preceding / 4);
  const heavy = Math.floor(preceding / 128);
  const limit = pro ? 1024 : 512;
  const recent = Math.min(preceding + 1, 128);
  return { short, heavy, limit, recent, selected: Math.min(limit, short) };
}
/** One channel of an interior CSA pooling window. The numbers are invented,
 * including the two learned views and the indexer's scores. */
export function poolingWindow(index: number, logit: number) {
  if (!Number.isInteger(index) || index < 0 || index > 2 || !Number.isFinite(logit))
    throw new RangeError('Invalid window');
  const a = [1, 3, 2, 2, 0, 1, 2, 4, 3, 0, 1, 3];
  const b = [6, 2, 3, 1, 1, 2, 2, 5, 4, 2, 0, 7];
  const start = index * 4;
  const values = a.slice(start, start + 4).concat(b.slice(start, start + 4));
  const logits = [0, 0, 0, 0, 0, 0, 0, logit];
  const weights = softmax(logits);
  const output = values.reduce((s, x, i) => s + x * weights[i]!, 0);
  return { values, weights, output, start };
}
