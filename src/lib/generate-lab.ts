/** Three ways to make new data: removing noise, a contest between two networks, and a map of pictures. */
import { closest, type Spot } from './classic-ml';
import { seeded } from './lesson-nets';

/** Two independent draws from the bell curve. */
export function bell(random: () => number): [number, number] {
  const r = Math.sqrt(-2 * Math.log(1 - random()));
  const a = 2 * Math.PI * random();
  return [r * Math.cos(a), r * Math.sin(a)];
}

// --- Diffusion. Every data dot stands for a small cloud, so the ideal denoiser has a formula. ---
export const CLOUD = 0.05;
export type Sample = { x: number; y: number; side: 0 | 1 };
export type Schedule = 'even' | 'cosine';
/** keep[t] scales the signal variance. It is a fraction of total variance only for unit-variance data. */
export function schedule(kind: Schedule, steps: number) {
  if (kind === 'cosine') {
    const f = (t: number) => Math.cos(((t / steps + 0.008) / 1.008) * (Math.PI / 2)) ** 2;
    return Array.from({ length: steps + 1 }, (_, t) => 0.001 + (0.999 * f(t)) / f(0));
  }
  // The classic straight line of betas, stretched so that any number of steps ends at the same noise.
  const keep = [1];
  for (let t = 1; t <= steps; t++) {
    const beta = (0.1 + ((20 - 0.1) * (t - 0.5)) / steps) / steps;
    keep.push(keep[t - 1]! * Math.exp(-beta));
  }
  return keep;
}
export const addNoise = (at: Spot, noise: Spot, keep: number): [number, number] => [
  Math.sqrt(keep) * at[0] + Math.sqrt(1 - keep) * noise[0],
  Math.sqrt(keep) * at[1] + Math.sqrt(1 - keep) * noise[1],
];
/** Best guess of the clean dot, given a noisy one: the average over the data, weighted by how well each fits. */
export function cleanGuess(data: readonly Sample[], at: Spot, keep: number) {
  const root = Math.sqrt(keep);
  const wide = keep * CLOUD ** 2 + 1 - keep;
  const fit = data.map(
    (d) => -((at[0] - root * d.x) ** 2 + (at[1] - root * d.y) ** 2) / (2 * wide),
  );
  const top = Math.max(...fit);
  const raw = fit.map((f) => Math.exp(f - top));
  const sum = raw.reduce((a, b) => a + b, 0);
  const weights = raw.map((r) => r / sum);
  const pull = (root * CLOUD ** 2) / wide;
  let x = 0;
  let y = 0;
  data.forEach((d, i) => {
    x += weights[i]! * (d.x + pull * (at[0] - root * d.x));
    y += weights[i]! * (d.y + pull * (at[1] - root * d.y));
  });
  return { guess: [x, y] as [number, number], weights };
}
export const noiseIn = (at: Spot, guess: Spot, keep: number): [number, number] => [
  (at[0] - Math.sqrt(keep) * guess[0]) / Math.sqrt(1 - keep),
  (at[1] - Math.sqrt(keep) * guess[1]) / Math.sqrt(1 - keep),
];
export type Want = { side?: 0 | 1; strength: number };
/** The guess after steering: go past the plain guess, towards the one for the wanted colour. */
export function steered(data: readonly Sample[], at: Spot, keep: number, want: Want) {
  const plain = cleanGuess(data, at, keep);
  const wanted = data.filter((d) => d.side === want.side);
  if (want.side === undefined || !wanted.length)
    return { ...plain, plain: plain.guess, own: undefined };
  const own = cleanGuess(wanted, at, keep).guess;
  return {
    ...plain,
    plain: plain.guess,
    own,
    guess: plain.guess.map((p, i) => p + want.strength * (own[i]! - p)) as [number, number],
  };
}
/** One step back. Here DDIM uses eta = 0 and DDPM uses the posterior variance. */
export function stepBack(
  at: Spot,
  guess: Spot,
  keep: number,
  before: number,
  fresh?: Spot,
): [number, number] {
  const e = noiseIn(at, guess, keep);
  const spread = fresh ? Math.sqrt(((1 - before) / (1 - keep)) * (1 - keep / before)) : 0;
  const along = Math.sqrt(Math.max(0, 1 - before - spread ** 2));
  return [0, 1].map(
    (i) => Math.sqrt(before) * guess[i]! + along * e[i]! + spread * (fresh?.[i] ?? 0),
  ) as [number, number];
}
/** Runs many dots from pure noise to data; result[t] holds every dot with t steps of noise left. */
export function generate(
  data: readonly Sample[],
  keep: readonly number[],
  count: number,
  fresh: boolean,
  want: Want,
  seed = 1,
) {
  const random = seeded(seed);
  const last = keep.length - 1;
  const all: [number, number][][] = Array(keep.length);
  all[last] = Array.from({ length: count }, () => bell(random));
  for (let t = last; t > 0; t--)
    all[t - 1] = all[t]!.map((at) =>
      stepBack(
        at,
        steered(data, at, keep[t]!, want).guess,
        keep[t]!,
        keep[t - 1]!,
        fresh && t > 1 ? bell(random) : undefined,
      ),
    );
  return all;
}

// --- A small network with two hidden layers, its backward pass, and Adam. ---
export type Small = {
  sizes: number[];
  p: Float64Array;
  m: Float64Array;
  v: Float64Array;
  t: number;
};
const count = (sizes: readonly number[]) =>
  sizes.slice(1).reduce((s, n, i) => s + n * (sizes[i]! + 1), 0);
export function small(sizes: number[], random: () => number): Small {
  const p = new Float64Array(count(sizes));
  let at = 0;
  for (let l = 1; l < sizes.length; l++) {
    const scale = Math.sqrt(2 / sizes[l - 1]!);
    for (let i = 0; i < sizes[l]! * sizes[l - 1]!; i++) p[at++] = scale * bell(random)[0];
    at += sizes[l]!;
  }
  return { sizes, p, m: new Float64Array(p.length), v: new Float64Array(p.length), t: 0 };
}
const LEAK = 0.2;
export function forward(net: Small, input: ArrayLike<number>) {
  const layers: Float64Array[] = [Float64Array.from(input)];
  let at = 0;
  for (let l = 1; l < net.sizes.length; l++) {
    const [from, to] = [net.sizes[l - 1]!, net.sizes[l]!];
    const x = layers[l - 1]!;
    const y = new Float64Array(to);
    for (let j = 0; j < to; j++) {
      let s = net.p[at + to * from + j]!;
      for (let i = 0; i < from; i++) s += net.p[at + j * from + i]! * x[i]!;
      y[j] = l < net.sizes.length - 1 && s < 0 ? LEAK * s : s;
    }
    layers.push(y);
    at += to * (from + 1);
  }
  return layers;
}
/** Adds the gradient for one example to `grad`; returns the gradient with respect to the input. */
export function backward(
  net: Small,
  layers: readonly Float64Array[],
  out: ArrayLike<number>,
  grad: Float64Array,
) {
  let d = Float64Array.from(out);
  let at = net.p.length;
  for (let l = net.sizes.length - 1; l > 0; l--) {
    const [from, to] = [net.sizes[l - 1]!, net.sizes[l]!];
    at -= to * (from + 1);
    const x = layers[l - 1]!;
    const next = new Float64Array(from);
    for (let j = 0; j < to; j++) {
      const g = l < net.sizes.length - 1 && layers[l]![j]! < 0 ? LEAK * d[j]! : d[j]!;
      grad[at + to * from + j]! += g;
      for (let i = 0; i < from; i++) {
        grad[at + j * from + i]! += g * x[i]!;
        next[i]! += g * net.p[at + j * from + i]!;
      }
    }
    d = next;
  }
  return d;
}
export function adam(net: Small, grad: Float64Array, rate: number, b1 = 0.5, b2 = 0.99) {
  net.t++;
  for (let i = 0; i < grad.length; i++) {
    net.m[i] = b1 * net.m[i]! + (1 - b1) * grad[i]!;
    net.v[i] = b2 * net.v[i]! + (1 - b2) * grad[i]! ** 2;
    net.p[i]! -=
      (rate * (net.m[i]! / (1 - b1 ** net.t))) / (Math.sqrt(net.v[i]! / (1 - b2 ** net.t)) + 1e-8);
  }
}

// --- The contest: a forger that makes dots and a judge that tells real from made. ---
const sig = (x: number) => 1 / (1 + Math.exp(-x));
/** −log of a sigmoid, without overflow. */
export const softLoss = (x: number) => Math.log1p(Math.exp(-Math.abs(x))) + Math.max(-x, 0);
export type Contest = {
  forger: Small;
  judge: Small;
  random: ReturnType<typeof seeded>;
  rounds: number;
  /** Minibatch losses measured before each of the two updates. */
  losses: [number, number][];
};
export function newContest(seed = 1): Contest {
  const random = seeded(seed);
  return {
    forger: small([2, 24, 24, 2], random),
    judge: small([2, 24, 24, 1], random),
    random,
    rounds: 0,
    losses: [],
  };
}
export const forge = (c: Contest, noise: Spot): [number, number] => {
  const out = forward(c.forger, noise).at(-1)!;
  return [out[0]!, out[1]!];
};
/** The judge's belief that a dot is real, between 0 and 1. */
export const judge = (c: Contest, at: Spot) => sig(forward(c.judge, at).at(-1)![0]!);
export const BATCH = 32;
export function contestRound(
  c: Contest,
  data: readonly Sample[],
  judgeRate: number,
  forgerRate: number,
) {
  const g = new Float64Array(c.judge.p.length);
  let judgeLoss = 0;
  for (let i = 0; i < BATCH; i++) {
    const real = data[Math.floor(c.random() * data.length)]!;
    const [a, b] = bell(c.random);
    const yes = forward(c.judge, [real.x + CLOUD * a, real.y + CLOUD * b]);
    const no = forward(c.judge, forge(c, bell(c.random)));
    const [ly, ln] = [yes.at(-1)![0]!, no.at(-1)![0]!];
    judgeLoss += (softLoss(ly) + softLoss(-ln)) / (2 * BATCH);
    backward(c.judge, yes, [(sig(ly) - 1) / (2 * BATCH)], g);
    backward(c.judge, no, [sig(ln) / (2 * BATCH)], g);
  }
  adam(c.judge, g, judgeRate);
  const h = new Float64Array(c.forger.p.length);
  const unused = new Float64Array(c.judge.p.length);
  let forgerLoss = 0;
  for (let i = 0; i < BATCH; i++) {
    const made = forward(c.forger, bell(c.random));
    const seen = forward(c.judge, made.at(-1)!);
    const l = seen.at(-1)![0]!;
    forgerLoss += softLoss(l) / BATCH;
    backward(c.forger, made, backward(c.judge, seen, [(sig(l) - 1) / BATCH], unused), h);
  }
  adam(c.forger, h, forgerRate);
  c.rounds++;
  c.losses.push([judgeLoss, forgerLoss]);
}
/** Which way a made dot should move to look more real to the judge. */
export function betterWay(c: Contest, at: Spot): [number, number] {
  const seen = forward(c.judge, at);
  const d = backward(
    c.judge,
    seen,
    [1 - sig(seen.at(-1)![0]!)],
    new Float64Array(c.judge.p.length),
  );
  return [d[0]!, d[1]!];
}
/** Share of the data that has a made dot nearby: low when the forger keeps making the same thing. */
export const covered = (data: readonly Sample[], made: readonly Spot[], near = 0.15) =>
  data.filter((d) => {
    const m = made[closest(made, d)]!;
    return Math.hypot(m[0] - d.x, m[1] - d.y) < near;
  }).length / data.length;
