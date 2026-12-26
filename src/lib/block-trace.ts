import reference from '../data/block-fixture.json';
import { matmul } from './lesson-math';
import { mix } from './lesson-llm';
import { relu, softmax } from './lesson-nets';

export const tokens = ['the', 'cat', 'sat'];
const small = [
  [1, 0, 1, 0],
  [0, 2, 0, 1],
  [1, 1, 0, 2],
];
const plus = (a: number[][], b: number[][]) => a.map((row, i) => row.map((v, j) => v + b[i]![j]!));
export function normalizeRow(r: number[], python: boolean) {
  const mean = r.reduce((a, b) => a + b, 0) / r.length;
  const spread = Math.sqrt(r.reduce((a, b) => a + (b - mean) ** 2, 0) / r.length);
  const divisor = python ? spread + 0.00001 : spread || 1;
  return { mean, spread, divisor, normalized: r.map((x) => (x - mean) / divisor) };
}

export function maskedRow(scores: number[], from: number, hidden: boolean) {
  const visible = scores.map((v, j) => (hidden && j > from ? -Infinity : v));
  const weights = softmax(visible);
  return { visible, weights };
}

/** Recalculate every step. In Python mode only the seeded parameter arrays
 * and the input rows are used from the fixture. The other arrays are test
 * oracles. */
export function traceBlock(python: boolean, input = python ? reference.x : small) {
  const normal = input.map((row) => normalizeRow(row, python));
  const h = normal.map((r) => r.normalized);
  const [q, k, v] = python
    ? ([matmul(h, reference.Wq), matmul(h, reference.Wk), matmul(h, reference.Wv)] as const)
    : ([h, h, h] as const);
  const dots = matmul(
    q,
    k[0]!.map((_, j) => k.map((r) => r[j]!)),
  );
  const scaled = dots.map((row) => row.map((d) => d / Math.sqrt(4)));
  const probs = scaled.map((row, i) => maskedRow(row, i, true).weights);
  const attn = probs.map((row) => mix(row, v));
  const a = plus(input, attn);
  const normal2 = a.map((row) => normalizeRow(row, python));
  const h2 = normal2.map((r) => r.normalized);
  const activated = python ? matmul(h2, reference.W1) : h2;
  const mid = activated.map((row) => row.map(relu));
  const ff = python
    ? matmul(mid, reference.W2)
    : mid.map((r) => r.map((n, j) => 0.5 * n - 0.5 * r[(j + 1) % r.length]!));
  const out = plus(a, ff);
  return {
    x: input,
    h,
    q,
    k,
    v,
    dots,
    scaled,
    probs,
    attn,
    a,
    normal,
    normal2,
    h2,
    activated,
    mid,
    ff,
    out,
    stages: [input, attn, a, ff, out],
    python,
  };
}
export type BlockResult = ReturnType<typeof traceBlock>;

export function ffFactors(result: BlockResult, r: number, c: number) {
  const row = result.mid[r]!;
  return row.map((activation, j) => {
    const weight = result.python
      ? reference.W2[j]![c]!
      : j === c
        ? 0.5
        : j === (c + 1) % row.length
          ? -0.5
          : 0;
    return { activation, weight, pre: result.activated[r]![j]!, contribution: activation * weight };
  });
}
