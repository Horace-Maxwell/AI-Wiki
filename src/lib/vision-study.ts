import { SIZE, recognise, grid, at, type Seen, type Grid } from './shape-cnn';

export const view = { maps1: [1, 3], pool1: [2, 4], maps2: [2, 8], pool2: [4, 10] } as const;
export const stages = ['maps1', 'pool1', 'maps2', 'pool2', 'score'] as const;
export type Stage = keyof typeof view;
export type Pick = { stage: Stage | 'score'; map: number; r: number; c: number };
/** Shape and channel count in the trained checkpoint. */
export const dims = [
  [22, 1],
  [20, 6],
  [10, 6],
  [8, 8],
  [4, 8],
] as const;

export const patch = (g: Grid, r: number, c: number, width: number) =>
  Array.from({ length: width * width }, (_, i) =>
    at(g, r + Math.floor(i / width), c + (i % width)),
  );
export const region = (p: Pick) => {
  if (p.stage === 'score') return;
  const [jump, width] = view[p.stage];
  return { r: p.r * jump, c: p.c * jump, width };
};
export function withoutField(g: Grid, p: Pick) {
  const f = region(p);
  if (!f) return;
  const out = { size: g.size, v: g.v.slice() };
  let changed = 0;
  for (let a = 0; a < f.width; a++)
    for (let b = 0; b < f.width; b++) {
      const idx = (f.r + a) * SIZE + f.c + b;
      if (out.v[idx] !== 0) changed++;
      out.v[idx] = 0;
    }
  return { out, changed };
}
export function occlusion(g: Grid, p: Pick, original: Seen) {
  const reduced = withoutField(g, p);
  if (!reduced || p.stage === 'score') return;
  const next = recognise(reduced.out);
  return {
    ...reduced,
    next,
    delta: next.shares.map((s, i) => s - original.shares[i]!),
    original: at(original[p.stage][p.map]!, p.r, p.c),
    value: at(next[p.stage][p.map]!, p.r, p.c),
  };
}
export function peak(g: Grid) {
  const k = g.v.indexOf(Math.max(...g.v));
  return { r: Math.floor(k / g.size), c: k % g.size };
}
export function selectStage(stage: Pick['stage'], p: Pick, s: Seen): Pick {
  if (stage === p.stage) return p;
  if (stage === 'score') return { stage, map: s.shares.indexOf(Math.max(...s.shares)), r: 0, c: 0 };
  const maps = s[stage];
  const map = p.stage === 'score' ? 0 : Math.min(p.map, maps.length - 1);
  const f = region(p);
  if (!f) return { stage, map, ...peak(maps[map]!) };
  const [jump, size] = view[stage];
  const cell = (a: number) =>
    Math.min(maps[0]!.size - 1, Math.max(0, Math.round((a + (f.width - size) / 2) / jump)));
  return { stage, map, r: cell(f.r), c: cell(f.c) };
}
export const stageTop = (maps: Grid[]) => Math.max(...maps.map((g) => Math.max(...g.v)), 1e-9);
export function heat(v: number, top: number): [number, number, number] {
  const a = Math.min(1, Math.max(0, v / (top || 1)));
  const stops = [
    [8, 19, 59],
    [29, 65, 210],
    [0, 198, 249],
    [85, 254, 229],
    [255, 246, 120],
  ];
  const i = Math.min(3, Math.floor(a * 4));
  return stops[i]!.map((s, k) => Math.round(s + (stops[i + 1]![k]! - s) * (a * 4 - i))) as [
    number,
    number,
    number,
  ];
}
export type VisionState = {
  hide?: boolean;
  ink: number[];
  pick: Pick;
  kernel: number[];
  stride: number;
  dilation: number;
  padding: number;
  out: [number, number];
  tool: 'pen' | 'eraser';
};
const valid = (v: unknown, max: number) =>
  typeof v === 'number' && Number.isInteger(v) && v >= 0 && v < max;
export function isVisionState(v: unknown): v is VisionState {
  if (!v || typeof v !== 'object') return false;
  const s = v as VisionState;
  if (!s.pick || !stages.includes(s.pick.stage)) return false;
  const [w, n] = dims[stages.indexOf(s.pick.stage) + 1] ?? [1, 4];
  return (
    valid(s.pick.r, w) &&
    valid(s.pick.c, w) &&
    valid(s.pick.map, n) &&
    ['pen', 'eraser'].includes(s.tool) &&
    Array.isArray(s.out) &&
    s.out.length === 2 &&
    s.out.every((p) => valid(p, 24)) &&
    valid(s.stride, 4) &&
    s.stride >= 1 &&
    valid(s.dilation, 4) &&
    s.dilation >= 1 &&
    valid(s.padding, 3) &&
    Array.isArray(s.kernel) &&
    s.kernel.length === 9 &&
    s.kernel.every((x) => Number.isFinite(x) && Math.abs(x) <= 100) &&
    Array.isArray(s.ink) &&
    s.ink.length === SIZE * SIZE &&
    s.ink.every((x) => Number.isFinite(x) && x >= 0 && x <= 1)
  );
}
export function restorePicture(s: VisionState) {
  const g = grid(SIZE);
  g.v.set(s.ink);
  return g;
}

/** A fixed 6-pixel square, moved 4 pixels at a time. Twenty-five real
 * forward passes, computed on demand and separately from the receptive field. */
export function coverAt(g: Grid, index: number) {
  const row = Math.floor(index / 5) * 4,
    col = (index % 5) * 4;
  const out = { size: SIZE, v: g.v.slice() };
  for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) out.v[(row + i) * SIZE + col + j] = 0;
  return { out, row, col };
}
export function sweepOcclusion(g: Grid) {
  const base = recognise(g).shares;
  return Array.from({ length: 25 }, (_, i) => {
    const { out, row, col } = coverAt(g, i);
    const shares = recognise(out).shares;
    return { row, col, shares, change: shares.map((x, j) => 100 * (x - base[j]!)) };
  });
}
