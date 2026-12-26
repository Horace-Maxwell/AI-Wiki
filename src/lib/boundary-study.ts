import {
  fitLine,
  fitMargin,
  marginAt,
  growTree,
  walk,
  layouts,
  score,
  makeMarks,
  closest,
  recentre,
  spread,
  type Layout,
  type Mark,
  type Spot,
  type Likeness,
} from './classic-ml';
import { sigmoid } from './lesson-nets';
export const methods = ['line', 'near', 'tree', 'margin'] as const;
export type Method = (typeof methods)[number];
export interface ClassicSettings {
  k: number;
  depth: number;
  border: Likeness;
  strict: number;
}
export interface ClassicSession extends ClassicSettings {
  method: Method;
  layout: Layout;
  seed: number;
  marks: Mark[];
  at: Spot;
  groups: number;
  task: number;
  draw: number;
  projection: number;
  showErrors: boolean;
  frame: number;
  fresh: number;
  sample: number;
  tracked?: number;
  tool: string;
}
export function validClassic(raw: unknown): raw is ClassicSession {
  const s = raw as ClassicSession;
  const whole = (v: number, a: number, b: number) => Number.isInteger(v) && v >= a && v <= b;
  const inside = (v: number) => Number.isFinite(v) && Math.abs(v) <= 1;
  return (
    !!s &&
    methods.includes(s.method) &&
    layouts.includes(s.layout) &&
    whole(s.k, 1, 25) &&
    whole(s.depth, 1, 10) &&
    ['line', 'curve'].includes(s.border) &&
    [0.1, 1, 10, 100].includes(s.strict) &&
    whole(s.seed, 0, 4294967295) &&
    whole(s.draw, 0, 4294967295) &&
    whole(s.task, 0, 1) &&
    whole(s.groups, 2, 5) &&
    whole(s.projection, 0, 100) &&
    typeof s.showErrors === 'boolean' &&
    Array.isArray(s.at) &&
    s.at.length === 2 &&
    s.at.every(inside) &&
    Array.isArray(s.marks) &&
    s.marks.length <= 250 &&
    (s.tracked === undefined || whole(s.tracked, 0, Math.max(0, s.marks.length - 1))) &&
    whole(s.frame, 0, 400) &&
    whole(s.sample, 0, 4294967295) &&
    whole(s.fresh, 0, s.sample) &&
    ['ask', 'blue', 'orange', 'erase'].includes(s.tool) &&
    s.marks.every(
      (m) =>
        m &&
        inside(m.x) &&
        inside(m.y) &&
        typeof m.test === 'boolean' &&
        (m.side === 0 || m.side === 1),
    )
  );
}
/** Only training labels enter a fit. Keep raw scores separate from the display
 * tint. In particular sigmoid(2 * SVM margin) is never reported as probability. */
export function trainBoundaries(points: readonly Mark[], settings: ClassicSettings) {
  const training = points.filter((m) => !m.test);
  if (!training.some((t) => t.side === 0) || !training.some((t) => t.side === 1)) return;
  const line = fitLine(training);
  const tree = growTree(training, settings.depth);
  const margin = fitMargin(training, settings.border, settings.strict);
  const k = Math.min(settings.k, training.length);
  // A bounded stable insertion queue avoids a full sort on every grid cell.
  const near = (p: Spot) => {
    const d = Array<number>(k).fill(Infinity),
      votes = Array<number>(k).fill(0);
    for (const m of training) {
      const z = Math.hypot(m.x - p[0], m.y - p[1]);
      if (z >= d[k - 1]!) continue;
      let i = k - 1;
      while (i > 0 && z < d[i - 1]!) {
        d[i] = d[i - 1]!;
        votes[i] = votes[i - 1]!;
        i--;
      }
      d[i] = z;
      votes[i] = m.side;
    }
    return votes.reduce((a, b) => a + b, 0) / k;
  };
  const linear = (p: Spot) => line.w[0] * p[0] + line.w[1] * p[1] + line.b;
  const treeOutput = (p: Spot) => {
    const leaf = walk(tree, p).at(-1)!;
    return leaf.blue / leaf.count;
  };
  const distance = (p: Spot) => marginAt(margin, p);
  return {
    line: {
      method: 'line' as const,
      ...line,
      value: (p: Spot) => sigmoid(linear(p)),
      decision: linear,
    },
    near: { method: 'near' as const, k, value: near, decision: (p: Spot) => near(p) - 0.5 },
    tree: {
      method: 'tree' as const,
      tree,
      value: treeOutput,
      decision: (p: Spot) => treeOutput(p) - 0.5,
    },
    margin: {
      method: 'margin' as const,
      margin,
      value: (p: Spot) => sigmoid(2 * distance(p)),
      decision: distance,
    },
  };
}
export type BoundarySet = NonNullable<ReturnType<typeof trainBoundaries>>;
export type Predictor = BoundarySet[Method];
export const classify = (m: Predictor, p: Spot): 0 | 1 => (m.decision(p) > 0 ? 1 : 0);
export const accuracy = (m: Predictor, points: readonly Mark[]) =>
  score(points, (x) => classify(m, x));
export function freshSample(layout: Layout, seed: number, index: number) {
  return makeMarks(layout, (seed + 4271 + index * 3917) >>> 0, 300).map((x) => ({
    ...x,
    test: true,
  }));
}
export function freshScores(models: BoundarySet, layout: Layout, seed: number, index: number) {
  const fresh = freshSample(layout, seed, index);
  return methods.map((m) => accuracy(models[m], fresh));
}
export function projectionAt(m: Mark, centre: Spot, way: Spot, fraction: number): Spot {
  const along = (m.x - centre[0]) * way[0] + (m.y - centre[1]) * way[1];
  return [
    m.x + fraction * (centre[0] + along * way[0] - m.x),
    m.y + fraction * (centre[1] + along * way[1] - m.y),
  ];
}
const scale = 480;
export const X = (v: number) => Number((((v + 1) * scale) / 2).toFixed(2));
export const Y = (v: number) => Number((((1 - v) * scale) / 2).toFixed(2));
/** Marching squares over sampled decisions. Split lines and nearest-neighbor
 * borders are illustrative at this resolution. Queries use the unbinned fit. */
export function regionPaths(m: Predictor, size = 80) {
  const pixel = scale / size;
  const buckets = Array<string>(24).fill(''),
    boundary: string[] = [];
  const values = Array.from({ length: size + 1 }, (_, j) =>
    Array.from({ length: size + 1 }, (_, i) =>
      m.decision([-1 + (2 * i) / size, 1 - (2 * j) / size]),
    ),
  );
  const smooth = m.method === 'line' || m.method === 'margin';
  for (let j = 0; j < size; j++) {
    let run = -1,
      start = 0;
    for (let i = 0; i <= size; i++) {
      const p = i < size ? m.decision([-1 + (2 * i + 1) / size, 1 - (2 * j + 1) / size]) : 0;
      const shade = Math.min(
        11,
        Math.floor(
          12 *
            Math.min(
              1,
              smooth ? Math.abs(Math.tanh(p * (m.method === 'margin' ? 1 : 0.5))) : Math.abs(p * 2),
            ),
        ),
      );
      const bucket = i < size ? (p > 0 ? 12 : 0) + shade : -1;
      if (run !== bucket) {
        if (run !== -1)
          buckets[run] +=
            `M${start * pixel} ${j * pixel}h${(i - start) * pixel}v${pixel}H${start * pixel}Z`;
        start = i;
        run = bucket;
      }
      if (i === size) continue;
      const corner = [
        [i, j],
        [i + 1, j],
        [i + 1, j + 1],
        [i, j + 1],
      ] as const;
      const cuts: string[] = [];
      for (let d = 0; d < 4; d++) {
        const [x, y] = corner[d]!,
          [x1, y1] = corner[(d + 1) % 4]!;
        const a = values[y]![x]!,
          b = values[y1]![x1]!;
        if (a > 0 === b > 0) continue;
        const t = smooth ? a / (a - b) : 0.5;
        cuts.push(
          `${((x + t * (x1 - x)) * pixel).toFixed(2)} ${((y + t * (y1 - y)) * pixel).toFixed(2)}`,
        );
      }
      for (let d = 0; d + 1 < cuts.length; d += 2) boundary.push(`M${cuts[d]}L${cuts[d + 1]}`);
    }
  }
  return { buckets, boundary: boundary.join('') };
}

export interface ClusterFrame {
  centres: Spot[];
  group?: number[];
  rounds: number;
  loss?: number;
  phase: 'start' | 'assign' | 'move';
  settled?: boolean;
}
/** Deterministic tie order. Retain an empty centre, as in recentre. */
export function clusterFrames(marks: Mark[], start: Spot[]): ClusterFrame[] {
  const frames: ClusterFrame[] = [{ centres: start, rounds: 0, phase: 'start' }];
  if (!start.length || !marks.length) return frames;
  let centres = start;
  let previous: number[] | undefined;
  for (let round = 0; round < 200; round++) {
    const group = marks.map((m) => closest(centres, m));
    if (previous?.every((v, i) => group[i] === v)) {
      frames.at(-1)!.settled = true;
      break;
    }
    frames.push({
      centres,
      group,
      rounds: round,
      loss: spread(marks, centres, group),
      phase: 'assign',
    });
    const moved = recentre(marks, centres, group);
    if (moved.every((p, j) => p[0] === centres[j]![0] && p[1] === centres[j]![1])) {
      frames.at(-1)!.settled = true;
      break;
    }
    centres = moved;
    frames.push({
      centres,
      group,
      rounds: round + 1,
      loss: spread(marks, centres, group),
      phase: 'move',
    });
    previous = group;
  }
  return frames;
}
