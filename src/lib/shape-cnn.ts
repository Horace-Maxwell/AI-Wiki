/** The small trained network behind the convolution explainer, with every step kept for inspection. */
import model from '../data/shape-cnn.json';
import { softmax } from './lesson-nets';

/** A square map of numbers, row by row. */
export type Grid = { size: number; v: Float64Array };
export const SIZE = model.size;
export const grid = (size: number): Grid => ({ size, v: new Float64Array(size * size) });
export const at = (g: Grid, r: number, c: number) =>
  r < 0 || c < 0 || r >= g.size || c >= g.size ? 0 : g.v[r * g.size + c]!;

export type Slide = { stride: number; padding: number; dilation: number };
export const plain: Slide = { stride: 1, padding: 0, dilation: 1 };
/** Cells the window covers from its first to its last row. */
export const reach = (window: number, dilation: number) => dilation * (window - 1) + 1;
export const outSize = (size: number, window: number, s: Slide) =>
  Math.floor((size + 2 * s.padding - reach(window, s.dilation)) / s.stride) + 1;

export function convolve(input: Grid, kernel: ArrayLike<number>, s: Slide = plain): Grid {
  const k = Math.sqrt(kernel.length);
  const out = grid(outSize(input.size, k, s));
  for (let r = 0; r < out.size; r++)
    for (let c = 0; c < out.size; c++) {
      let sum = 0;
      for (let i = 0; i < k; i++)
        for (let j = 0; j < k; j++)
          sum +=
            kernel[i * k + j]! *
            at(
              input,
              r * s.stride - s.padding + i * s.dilation,
              c * s.stride - s.padding + j * s.dilation,
            );
      out.v[r * out.size + c] = sum;
    }
  return out;
}
export function pool(input: Grid): Grid {
  const out = grid(input.size / 2);
  for (let r = 0; r < out.size; r++)
    for (let c = 0; c < out.size; c++)
      out.v[r * out.size + c] = Math.max(
        at(input, 2 * r, 2 * c),
        at(input, 2 * r, 2 * c + 1),
        at(input, 2 * r + 1, 2 * c),
        at(input, 2 * r + 1, 2 * c + 1),
      );
  return out;
}
export const kernel1 = (k: number) => model.c1.w.slice(k * 9, k * 9 + 9);
export const kernel2 = (k: number, from: number) =>
  model.c2.w.slice((k * 6 + from) * 9, (k * 6 + from) * 9 + 9);
export const bias1 = model.c1.b;
export const bias2 = model.c2.b;

/** Sum of one filter over all input maps, plus its bias, before ReLU. */
function layer(inputs: Grid[], kernels: number[][], bias: number) {
  const out = grid(inputs[0]!.size - 2);
  out.v.fill(bias);
  inputs.forEach((input, i) => convolve(input, kernels[i]!).v.forEach((x, p) => (out.v[p]! += x)));
  return out;
}
const relu = (g: Grid): Grid => ({ size: g.size, v: g.v.map((x) => Math.max(0, x)) });

export function recognise(picture: Grid) {
  const raw1 = bias1.map((b, k) => layer([picture], [kernel1(k)], b));
  const maps1 = raw1.map(relu);
  const pool1 = maps1.map(pool);
  const raw2 = bias2.map((b, k) =>
    layer(
      pool1,
      pool1.map((_, from) => kernel2(k, from)),
      b,
    ),
  );
  const maps2 = raw2.map(relu);
  const pool2 = maps2.map(pool);
  // What each of the last 8 maps adds to each class score.
  const parts = model.names.map((_, n) =>
    pool2.map((g, m) => g.v.reduce((sum, x, p) => sum + x * model.out.w[n * 128 + m * 16 + p]!, 0)),
  );
  const scores = parts.map((p, n) => p.reduce((a, b) => a + b, model.out.b[n]!));
  return { raw1, maps1, pool1, raw2, maps2, pool2, parts, scores, shares: softmax(scores) };
}
export type Seen = ReturnType<typeof recognise>;

/** Drag a round brush from one point to another: solid inside, one soft pixel at the rim. */
export function brush(
  picture: Grid,
  from: readonly [number, number],
  to: readonly [number, number],
  radius = 0.8,
  value = 1,
): Grid {
  const [x0, y0] = from;
  const dx = to[0] - x0;
  const dy = to[1] - y0;
  return {
    size: picture.size,
    v: picture.v.map((old, p) => {
      const x = (p % picture.size) + 0.5;
      const y = Math.floor(p / picture.size) + 0.5;
      const t = Math.min(
        1,
        Math.max(0, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy + 1e-9)),
      );
      const ink = Math.min(
        1,
        Math.max(0, radius + 0.5 - Math.hypot(x - x0 - t * dx, y - y0 - t * dy)),
      );
      return value ? Math.max(old, ink) : Math.min(old, 1 - ink);
    }),
  };
}
const lines = (...runs: (readonly [number, number])[][]) =>
  runs.reduce((g, run) => run.slice(1).reduce((h, to, i) => brush(h, run[i]!, to), g), grid(SIZE));
/** Starting drawings, in the order of the model's class names. */
export const samples = [
  lines(
    Array.from({ length: 25 }, (_, i) => {
      const turn = (i * Math.PI) / 12;
      return [11 + 7 * Math.cos(turn), 11 + 7 * Math.sin(turn)] as const;
    }),
  ),
  lines([
    [5, 5],
    [17, 5],
    [17, 17],
    [5, 17],
    [5, 5],
  ]),
  lines([
    [11, 4],
    [18, 17],
    [4, 17],
    [11, 4],
  ]),
  lines(
    [
      [5, 5],
      [17, 17],
    ],
    [
      [17, 5],
      [5, 17],
    ],
  ),
];
