import {
  bell,
  forge,
  forward,
  softLoss,
  addNoise,
  type Contest,
  type Schedule,
  type Small,
} from './generate-lab';
import { layouts, type Layout, type Mark, type Spot } from './classic-ml';
import { seeded } from './lesson-nets';
import { decode, encode, filled, SIZE, type Filled } from './shape-vae';
export const COUNT = 160;
export const kinds: Filled[] = ['circle', 'square', 'triangle'];
export const choices = ['diffusion', 'gan', 'vae'];
export type Way = 'out' | 'back';
export type Colour = 'any' | 'blue' | 'orange';
export function progressFrames(steps: number, way: Way) {
  const key = [0, Math.round(steps / 3), Math.round((steps * 2) / 3), steps];
  return way === 'out' ? key : key.reverse();
}
export function forwardCloud(marks: Mark[], noises: Spot[], keep: number[]) {
  return keep.map((k) => marks.map((m, i) => addNoise([m.x, m.y], noises[i]!, k)));
}
/** This exact decomposition follows the seeded sampler's draw order. */
export function reverseParts(
  t: number,
  index: number,
  keep: number[],
  fresh: boolean,
  seed: number,
  size = COUNT,
) {
  if (t < 1 || t >= keep.length || index < 0 || index >= size) return;
  const before = keep[t - 1]!,
    now = keep[t]!;
  const sigma = fresh && t > 1 ? Math.sqrt(((1 - before) / (1 - now)) * (1 - now / before)) : 0;
  let noise: Spot = [0, 0];
  if (sigma) {
    const r = seeded(seed);
    for (let i = 0; i < (keep.length - t) * size + index; i++) bell(r);
    noise = bell(r);
  }
  return {
    clean: Math.sqrt(before),
    direction: Math.sqrt(Math.max(0, 1 - before - sigma ** 2)),
    sigma,
    noise,
  };
}
export const traceGAN = (c: Contest, z: Spot) => {
  const fake = forge(c, z);
  const logit = forward(c.judge, fake).at(-1)![0]!;
  return { fake, loss: softLoss(logit), logit };
};
export function encodedTrip(picture: number[], to: Filled, size: number, time: number) {
  const from = encode(picture).middle;
  const end = encode(filled(to, size)).middle;
  const mix = (t: number): [number, number] => [
    from[0] + (end[0] - from[0]) * t,
    from[1] + (end[1] - from[1]) * t,
  ];
  const place = mix(time / 100);
  return {
    from,
    end,
    place,
    output: decode(place),
    panels: [0, 0.25, 0.5, 0.75, 1].map((k) => decode(mix(k))),
  };
}
export const pathPlot = (p: Spot[], x: (v: number) => number, y: (v: number) => number) =>
  p.length ? 'M' + p.map(([a, b]) => x(a) + ' ' + y(b)).join('L') : '';
/** Store optimizer state and the current PRNG cursor so resuming never replays thousands of updates. */
function packNet(net: Small) {
  return { p: [...net.p], m: [...net.m], v: [...net.v], t: net.t };
}
export function packGAN(c: Contest) {
  return {
    forger: packNet(c.forger),
    judge: packNet(c.judge),
    seed: c.random.state(),
    rounds: c.rounds,
    losses: c.losses.slice(-4000),
  };
}
type Bundle = ReturnType<typeof packGAN>;
export function unpackGAN(c: Bundle): Contest {
  const net = ({ p, m, v, t }: Bundle['forger'], out: number): Small => ({
    sizes: [2, 24, 24, out],
    p: Float64Array.from(p),
    m: Float64Array.from(m),
    v: Float64Array.from(v),
    t,
  });
  return {
    forger: net(c.forger, 2),
    judge: net(c.judge, 1),
    rounds: c.rounds,
    losses: c.losses,
    random: seeded(c.seed),
  };
}
export interface GenState {
  part: number;
  layout?: Layout;
  marks: Mark[];
  tool: 'pick' | 'blue' | 'orange';
  way: Way;
  steps: number;
  plan: Schedule;
  fresh: boolean;
  want: Colour;
  strength: number;
  seed: number;
  left: number;
  follow: number;
  speed: number;
  contest: Bundle;
  judgeRate: number;
  ganDot: number;
  kind?: Filled;
  size: number;
  picture: number[];
  pen: number;
  place?: [number, number];
  draws: number;
  to: Filled;
  time: number;
  pixel?: number;
  showLoss: boolean;
  magnify: boolean;
}
export function validGen(x: unknown): x is GenState {
  const s = x as GenState;
  const num = (v: number, a: number, b: number) => Number.isFinite(v) && v >= a && v <= b;
  const int = (v: number, a: number, b: number) => Number.isInteger(v) && num(v, a, b);
  const seed = (v: number) => int(v, 0, 4294967295);
  const vec = (v: number[], n: number, min = -1e9, max = 1e9) =>
    Array.isArray(v) && v.length === n && v.every((t) => num(t, min, max));
  const net = (v: Bundle['forger'], n: number) =>
    !!v && v.t === s.contest.rounds && vec(v.p, n) && vec(v.m, n) && vec(v.v, n, 0);
  return (
    !!s &&
    int(s.part, 0, 2) &&
    (s.layout === undefined || layouts.includes(s.layout)) &&
    Array.isArray(s.marks) &&
    s.marks.length <= 250 &&
    s.marks.every(
      (m) =>
        m &&
        num(m.x, -1, 1) &&
        num(m.y, -1, 1) &&
        (m.side === 0 || m.side === 1) &&
        typeof m.test === 'boolean',
    ) &&
    ['pick', 'blue', 'orange'].includes(s.tool) &&
    ['out', 'back'].includes(s.way) &&
    [3, 10, 40].includes(s.steps) &&
    ['cosine', 'even'].includes(s.plan) &&
    typeof s.fresh === 'boolean' &&
    ['any', 'blue', 'orange'].includes(s.want) &&
    num(s.strength, 0, 4) &&
    seed(s.seed) &&
    int(s.left, 0, s.steps) &&
    int(s.follow, 0, 249) &&
    [0.5, 1, 2].includes(s.speed) &&
    s.contest &&
    seed(s.contest.seed) &&
    seed(s.contest.rounds) &&
    net(s.contest.forger, 722) &&
    net(s.contest.judge, 697) &&
    Array.isArray(s.contest.losses) &&
    s.contest.losses.length === Math.min(s.contest.rounds, 4000) &&
    s.contest.losses.every((v) => vec(v, 2, 0, 1e12)) &&
    [0.0003, 0.004, 0.03].includes(s.judgeRate) &&
    int(s.ganDot, 0, COUNT - 1) &&
    (s.kind === undefined || kinds.includes(s.kind)) &&
    num(s.size, 2.5, 6.5) &&
    vec(s.picture, SIZE ** 2, 0, 1) &&
    int(s.pen, 0, 1) &&
    (s.place === undefined || vec(s.place, 2, -100, 100)) &&
    seed(s.draws) &&
    kinds.includes(s.to) &&
    int(s.time, -1, 100) &&
    typeof s.magnify === 'boolean' &&
    (s.pixel === undefined || int(s.pixel, 0, SIZE ** 2 - 1)) &&
    typeof s.showLoss === 'boolean'
  );
}
