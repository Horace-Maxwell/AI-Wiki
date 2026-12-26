import { SHAPE, type Mlp } from './backprop-net';
import type { Pattern } from './lesson-nets';
export const differenceSteps: readonly number[] = [
  0.1, 0.01, 0.001, 0.0001, 1e-5, 1e-6, 1e-8, 1e-10,
];
export interface Snapshot {
  delta?: number;
  seed: number;
  pattern: Pattern;
  net: Mlp;
  input: [number, number];
  side: number;
  rate: number;
  count: number;
  history: number[];
  selected: string;
  pinned: boolean;
}
const bounded = (v: unknown, bound: number): v is number =>
  Number.isFinite(v) && Math.abs(v as number) <= bound;
const vector = (v: unknown, n: number, limit: number): v is number[] =>
  Array.isArray(v) && v.length === n && v.every((t) => bounded(t, limit));
const index = (v: number, max: number) => Number.isInteger(v) && v >= 0 && v <= max;
function validSelection(id: string) {
  if (id === 'loss') return true;
  if (typeof id !== 'string' || !/^(?:[nb]-[012]-[012]|w-[012]-[012]-[012])$/.test(id))
    return false;
  const [, l, j, i] = id.split('-').map(Number);
  return j! < SHAPE[l! + 1]! && (i === undefined || i < SHAPE[l!]!);
}
export function validSnapshot(v: unknown): v is Snapshot {
  if (!v || typeof v !== 'object') return false;
  const s = v as Snapshot,
    n = s.net;
  if (
    !n ||
    !['tanh', 'relu', 'sigmoid'].includes(n.bend) ||
    !['ring', 'xor', 'halves'].includes(s.pattern) ||
    !index(s.count, 4000) ||
    !index(s.seed, 4294967295) ||
    !index(s.side, 1) ||
    (s.delta !== undefined && !differenceSteps.includes(s.delta)) ||
    !vector(s.input, 2, 1) ||
    !bounded(s.rate, 2) ||
    s.rate < 0.05 ||
    !validSelection(s.selected) ||
    typeof s.pinned !== 'boolean' ||
    !vector(s.history, s.count, 1e10) ||
    !Array.isArray(n.w) ||
    !Array.isArray(n.b) ||
    n.w.length !== 3 ||
    n.b.length !== 3
  )
    return false;
  return n.w.every(
    (row, i) =>
      Array.isArray(row) &&
      row.length === SHAPE[i + 1] &&
      row.every((v) => vector(v, SHAPE[i]!, 100)) &&
      vector(n.b[i], SHAPE[i + 1]!, 100),
  );
}
