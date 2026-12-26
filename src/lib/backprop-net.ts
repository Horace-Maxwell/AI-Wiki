/** A small fully connected network that keeps every forward value and every slope. */
import { seeded, type Dot } from './lesson-nets';

// Keep the small tail of the probability and its derivative, as in check-gradient.py.
const sigmoid = (x: number) => {
  const exp = Math.exp(-Math.abs(x));
  return (x >= 0 ? 1 : exp) / (1 + exp);
};

export type Bend = 'tanh' | 'relu' | 'sigmoid';
export type Mlp = {
  bend: Bend;
  /** w[layer][to][from] */
  w: number[][][];
  /** b[layer][to] */
  b: number[][];
};
export const bends: Record<Bend, { f: (z: number) => number; slope: (z: number) => number }> = {
  tanh: { f: Math.tanh, slope: (z) => 1 - Math.tanh(z) ** 2 },
  relu: { f: (z) => Math.max(0, z), slope: (z) => (z > 0 ? 1 : 0) },
  sigmoid: { f: sigmoid, slope: (z) => sigmoid(z) * sigmoid(-z) },
};
export const SHAPE = [2, 3, 3, 1] as const;
/** Starting weights that learn all three patterns with tanh. */
export const START = 3;

export function makeMlp(bend: Bend, seed: number, shape: readonly number[] = SHAPE): Mlp {
  const random = seeded(seed);
  const pick = () => Math.round((random() * 2 - 1) * 120) / 100;
  return {
    bend,
    w: shape
      .slice(1)
      .map((to, l) => Array.from({ length: to }, () => Array.from({ length: shape[l]! }, pick))),
    b: shape.slice(1).map((to) => Array.from({ length: to }, () => pick() / 2)),
  };
}

export function forward(net: Mlp, input: readonly number[]) {
  const a: number[][] = [[...input]];
  const z: number[][] = [];
  net.w.forEach((rows, l) => {
    const sums = rows.map((row, j) => row.reduce((s, w, i) => s + w * a[l]![i]!, net.b[l]![j]!));
    z.push(sums);
    a.push(sums.map(l === net.w.length - 1 ? sigmoid : bends[net.bend].f));
  });
  return { a, z, out: a.at(-1)![0]! };
}
/** −ln of the probability given to the right answer, worked out from z so it never overflows. */
export const lossOf = (net: Mlp, input: readonly number[], side: number) => {
  const z = forward(net, input).z.at(-1)![0]!;
  return lossOfLogit(z, side);
};
export const lossOfLogit = (z: number, side: number) =>
  Math.log1p(Math.exp(-Math.abs(z))) + Math.max(side ? -z : z, 0);

/** Slopes of the loss for one dot, from the output back to the first layer. */
export function backward(net: Mlp, input: readonly number[], side: number) {
  const seen = forward(net, input);
  const last = net.w.length - 1;
  const dz: number[][] = [];
  /** da[l] belongs to the outputs of layer l; the last one is the slope at p. */
  const da: number[][] = [];
  dz[last] = [side ? -sigmoid(-seen.z[last]![0]!) : seen.out];
  const z = seen.z[last]![0]!;
  // Avoid cancellation in the complement when p rounds to 1.
  da[last] = [side ? -(1 + Math.exp(-z)) : 1 + Math.exp(z)];
  for (let l = last - 1; l >= 0; l--) {
    da[l] = net.w[l]!.map((_, j) =>
      net.w[l + 1]!.reduce((s, row, k) => s + dz[l + 1]![k]! * row[j]!, 0),
    );
    dz[l] = da[l]!.map((d, j) => d * bends[net.bend].slope(seen.z[l]![j]!));
  }
  const dw = net.w.map((rows, l) =>
    rows.map((row, j) => row.map((_, i) => dz[l]![j]! * seen.a[l]![i]!)),
  );
  return { ...seen, da, dz, dw, loss: lossOfLogit(z, side) };
}
export type Pass = ReturnType<typeof backward>;

/** Average slopes over a set of dots. */
export function slopes(net: Mlp, data: readonly Dot[]) {
  const dw = net.w.map((rows) => rows.map((row) => row.map(() => 0)));
  const db = net.b.map((row) => row.map(() => 0));
  for (const d of data) {
    const pass = backward(net, [d.x, d.y], d.side);
    pass.dz.forEach((row, l) =>
      row.forEach((v, j) => {
        db[l]![j]! += v / data.length;
        pass.dw[l]![j]!.forEach((g, i) => (dw[l]![j]![i]! += g / data.length));
      }),
    );
  }
  return { dw, db };
}
export const move = (net: Mlp, s: ReturnType<typeof slopes>, rate: number): Mlp => ({
  bend: net.bend,
  w: net.w.map((rows, l) => rows.map((row, j) => row.map((w, i) => w - rate * s.dw[l]![j]![i]!))),
  b: net.b.map((row, l) => row.map((b, j) => b - rate * s.db[l]![j]!)),
});
export const meanLoss = (net: Mlp, data: readonly Dot[]) =>
  data.reduce((s, d) => s + lossOf(net, [d.x, d.y], d.side), 0) / data.length;
export const correct = (net: Mlp, data: readonly Dot[]) =>
  data.filter((d) => forward(net, [d.x, d.y]).out > 0.5 === (d.side === 1)).length;
/** Typical slope size in each layer: the mean size over its weights. */
export const layerSize = (s: ReturnType<typeof slopes>) =>
  s.dw.map((rows) => {
    const all = rows.flat();
    return all.reduce((t, v) => t + Math.abs(v), 0) / all.length;
  });
/** A copy with one weight changed. */
export const withWeight = (net: Mlp, l: number, j: number, i: number, value: number): Mlp => ({
  ...net,
  w: net.w.map((rows, a) =>
    a !== l
      ? rows
      : rows.map((row, b) => (b !== j ? row : row.map((w, c) => (c === i ? value : w)))),
  ),
});

export type Parameter = { l: number; j: number; i?: number };
export const readWeight = (net: Mlp, { l, j, i }: Parameter) =>
  i === undefined ? net.b[l]![j]! : net.w[l]![j]![i]!;
export const changeWeight = (net: Mlp, { l, j, i }: Parameter, value: number): Mlp =>
  i === undefined
    ? {
        ...net,
        b: net.b.map((row, a) => (a === l ? row.map((v, b) => (j === b ? value : v)) : row)),
      }
    : withWeight(net, l, j, i, value);
export const slopeAt = (s: ReturnType<typeof slopes>, { l, j, i }: Parameter) =>
  i === undefined ? s.db[l]![j]! : s.dw[l]![j]![i]!;
export function checkParameter(
  net: Mlp,
  input: readonly number[],
  side: number,
  p: Parameter,
  delta: number,
) {
  const base = readWeight(net, p);
  const sample = (x: number) => {
    const changed = changeWeight(net, p, base + x);
    const pass = forward(changed, input);
    return { loss: lossOfLogit(pass.z.at(-1)![0]!, side), hidden: pass.z.slice(0, -1).flat() };
  };
  const lo = sample(-delta),
    mid = sample(0),
    hi = sample(delta);
  const atCorner =
    net.bend === 'relu' &&
    lo.hidden.some((z, i) => {
      const y = mid.hidden[i]!,
        x = hi.hidden[i]!;
      return Math.min(x, y, z) <= 0 && Math.max(x, y, z) > 0;
    });
  const center = (hi.loss - lo.loss) / (2 * delta);
  const oneSided = (hi.loss - mid.loss) / delta;
  const pass = backward(net, input, side);
  const analytic = slopeAt({ dw: pass.dw, db: pass.dz }, p);
  return {
    analytic,
    center,
    oneSided,
    lo: lo.loss,
    hi: hi.loss,
    mid: mid.loss,
    atCorner,
    error: Math.abs(analytic - center),
  };
}
/** Preserve true sample indices and sharp spikes when the line is long. */
export function lossPoints(losses: number[], buckets = 160) {
  const d = Math.max(1, Math.ceil(losses.length / buckets));
  const keep = new Set([0, losses.length - 1]);
  for (let i = 0; i < losses.length; i += d) {
    let low = i,
      high = i;
    for (let j = i + 1; j < Math.min(i + d, losses.length); j++) {
      if (losses[j]! < losses[low]!) low = j;
      if (losses[j]! > losses[high]!) high = j;
    }
    keep.add(low);
    keep.add(high);
  }
  return losses.length
    ? [...keep].sort((a, b) => a - b).map((step) => ({ step, loss: losses[step]! }))
    : [];
}
export function singleStep(net: Mlp, data: readonly Dot[], rate: number) {
  const next = move(net, slopes(net, data), rate);
  // Very large rates with ReLU can blow up. Keep the last inspectable network.
  const ok = [...next.w.flat(2), ...next.b.flat()].every(
    (v) => Number.isFinite(v) && Math.abs(v) <= 100,
  );
  return ok ? next : undefined;
}
