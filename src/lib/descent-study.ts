import {
  lands,
  walkers,
  type Step,
  type Point,
  type Walker,
  type Land,
  type LandName,
  type Plan,
  type Squeeze,
} from './descent-lab';
export const rates = [0.01, 0.03, 0.1, 0.3, 1];
export const STEPS = 120;
export type Paths = Record<Walker, Step[]>;
export const swatches: Record<Walker, string> = {
  sgd: '#57c2ff',
  momentum: '#b395ff',
  nesterov: '#ff8cac',
  adagrad: '#68fb8d',
  rmsprop: '#35f8ee',
  adam: '#ffd357',
};
export const formula: Record<LandName, string> = {
  valley: '0.05x² + y²',
  bend: '0.2(1 − x)² + (y − x²)²',
  saddle: '0.5y² − 0.5x² + 0.08x⁴',
  bowls: '0.12x² + 0.3y² − 0.3 exp(−4((x + 2)² + y²))',
};
export const low = (land: Land) => Math.min(...land.best.map((p) => land.f(p)));
export const gap = (land: Land, p: Point) => Math.max(0, land.f(p) - low(land));
export const distance = (land: Land, p: Point) =>
  Math.min(...land.best.map((b) => Math.hypot(p[0] - b[0], p[1] - b[1])));
export const inside = (land: Land, p: Point) => p.every((v) => Math.abs(v) <= land.reach + 1e-10);
export function readAt(p: Step[], t: number, start: Point) {
  return t < 1 ? start : p[Math.min(t, p.length) - 1]!.to;
}

export const plotW = 760,
  plotH = 492;
/** Project a square mesh. Height is scaled by a monotone log1p transform. */
export function perspective(land: Land, angle: number) {
  const a = (angle * Math.PI) / 180,
    c = Math.cos(a),
    s = Math.sin(a);
  const bound = Math.abs(c) + Math.abs(s);
  const range = land.reach;
  const minimum = low(land);
  let peak = minimum;
  for (let i = -24; i <= 24; i++)
    for (let j = -24; j <= 24; j++)
      peak = Math.max(peak, land.f([(range * i) / 24, (range * j) / 24]));
  const scale = (h: number) =>
    Math.log1p((Math.max(0, h - minimum) * 9) / (peak - minimum)) / Math.log(10);
  const position = ([x, y]: Point, elevation: number) => {
    const u = x / range / bound,
      v = y / range / bound;
    const depth = s * u + c * v;
    return {
      x: +(380 + (c * u - s * v) * 332).toFixed(4),
      y: +(290 - 159 * depth - elevation * 93).toFixed(4),
      depth,
      elevation,
    };
  };
  const project = (p: Point) => position(p, scale(land.f(p)));
  return { project, position, peak, minimum, scale };
}
export const overhead = ([x, y]: Point, land: Land) => ({
  x: (1 + x / land.reach) * 250,
  y: (1 - y / land.reach) * 250,
});
export type Project = (p: Point) => { x: number; y: number };
/** Draw along the surface between updates. Never connect across a hidden off-map segment. */
export function trail(land: Land, steps: Step[], at: number, project: Project, in3d: boolean) {
  let d = '',
    active = false;
  const add = (p: Point) => {
    if (!inside(land, p)) {
      active = false;
      return;
    }
    const { x, y } = project(p);
    d += (active ? 'L' : 'M') + x.toFixed(2) + ' ' + y.toFixed(2);
    active = true;
  };
  for (let i = 0; i < Math.min(at, steps.length); i++) {
    const s = steps[i]!;
    if (i === 0) add(s.at);
    const pieces = in3d
      ? Math.min(36, Math.max(1, Math.ceil((16 * Math.hypot(...s.move)) / land.reach)))
      : 1;
    for (let j = 1; j < pieces; j++)
      add([s.at[0] + (s.move[0] * j) / pieces, s.at[1] + (s.move[1] * j) / pieces]);
    add(s.to);
  }
  return d;
}

export interface DescentSession {
  name: LandName;
  start: Point;
  look: Walker;
  shown: Walker[];
  plan: Plan;
  rate: number;
  noise: number;
  step: number;
  angle: number;
  flat: boolean;
  speed: number;
  kind: Squeeze;
  level: number;
  count: number;
  dotNoise: number;
  seed: number;
  bump: number;
}
export function readDescent(raw: unknown): DescentSession | undefined {
  const s = raw as DescentSession;
  const real = (x: number, a: number, b: number) => Number.isFinite(x) && x >= a && x <= b;
  const whole = (x: number, a: number, b: number) => Number.isInteger(x) && real(x, a, b);
  if (
    !s ||
    typeof s.name !== 'string' ||
    !Object.hasOwn(lands, s.name) ||
    !Array.isArray(s.start) ||
    s.start.length !== 2 ||
    !inside(lands[s.name], s.start) ||
    !s.start.every(Number.isFinite) ||
    !walkers.includes(s.look) ||
    !Array.isArray(s.shown) ||
    !s.shown.includes(s.look) ||
    s.shown.length > walkers.length ||
    !s.shown.every((w) => walkers.includes(w)) ||
    new Set(s.shown).size !== s.shown.length ||
    !['same', 'warm', 'fall'].includes(s.plan) ||
    !rates.includes(s.rate) ||
    !real(s.noise, 0, 2) ||
    !whole(s.step, 0, STEPS) ||
    !whole(s.angle, 0, 359) ||
    typeof s.flat !== 'boolean' ||
    ![0.5, 1, 2].includes(s.speed) ||
    !['none', 'square', 'absolute'].includes(s.kind) ||
    !whole(s.level, 0, 10) ||
    !whole(s.count, 6, 60) ||
    !real(s.dotNoise, 0, 0.6) ||
    !whole(s.seed, 0, 0xffffffff) ||
    !whole(s.bump, 0, 14)
  )
    return;
  return s;
}
