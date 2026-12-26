import { reader, UNITS, type Kind, type Item, type Part, type Step } from './memory-nets';

export function splitCell(now: Step, old: Step | undefined, unit: number, kind: Kind) {
  const keep = now.parts.keep?.[unit]?.out ?? 0;
  const write = kind === 'lstm' ? now.parts.write![unit]!.out : 1 - keep;
  const fresh = now.parts.new![unit]!.out;
  const prior = old?.memory[unit] ?? 0;
  const reset = now.parts.reset?.[unit]?.out;
  const show = now.parts.show?.[unit]?.out;
  return {
    prior,
    keep,
    write,
    fresh,
    retained: prior * keep,
    proposal: fresh * write,
    reset,
    show,
    h: now.h[unit]!,
    memory: now.memory[unit]!,
  };
}
/** A forward-mode derivative along the selected number. The last step
 * matches the corresponding component of the reverse-mode gradient.
 * Marks are fixed discrete features. The two bias terms have zero tangent. */
export function sensitivity(kind: Kind, seq: Step[], index: number) {
  const zeros = () => Array<number>(UNITS).fill(0);
  let dh = zeros(),
    dc = zeros();
  return seq.map((step, t) => {
    const du = t === index ? 1 : 0;
    const gate = (part: Part, j: number) => {
      const g = step.parts[part]?.[j];
      if (!g) return 0;
      const dz = g.x[0]! * du + g.h.reduce((s, w, i) => s + w * dh[i]!, 0);
      return dz * g.out * (1 - g.out);
    };
    const result = dh.map((_, j) => {
      const { prior, keep, write, fresh, reset, show } = splitCell(step, seq[t - 1], j, kind);
      const freshNode = step.parts.new![j]!;
      const scaled = freshNode.h.reduce((s, w, i) => s + w * dh[i]!, 0);
      const previousSum = freshNode.h.reduce(
        (s, w, i) => s + w * (seq[t - 1]?.h[i] ?? 0),
        freshNode.b2,
      );
      const dFresh =
        (1 - fresh * fresh) *
        (freshNode.x[0]! * du + (reset ?? 1) * scaled + gate('reset', j) * previousSum);
      const dKeep = gate('keep', j),
        dWrite = kind === 'lstm' ? gate('write', j) : -dKeep;
      const dMemory = keep * dc[j]! + dKeep * prior + dWrite * fresh + write * dFresh;
      const exposed = Math.tanh(step.memory[j]!);
      const dH =
        show === undefined
          ? dMemory
          : gate('show', j) * exposed + show * (1 - exposed * exposed) * dMemory;
      return { dMemory, dH };
    });
    dc = result.map((s) => s.dMemory);
    dh = result.map((s) => s.dH);
    const answer = reader(kind).w.reduce((s, w, i) => s + w * dh[i]!, 0);
    return { dh, dc, answer };
  });
}
export const magnitude = (rows: number[][]) =>
  Math.max(1, Math.ceil(Math.max(...rows.flat().map(Math.abs)) * 4) / 4);
export function spanFor(count: number, current: number, capacity: number) {
  const n = Math.max(1, Math.min(count, capacity)),
    start = Math.max(0, Math.min(current - Math.floor(n / 2), count - n));
  return { start, end: start + n, count: n };
}
export type MemorySession = {
  kind: Kind;
  items: Item[];
  at: number;
  unit: number;
  w: number;
  back: number;
  bent: number;
  seed: number;
};
const within = (n: number, a: number, b: number) => Number.isInteger(n) && n >= a && n <= b;
export function memorySession(v: unknown): v is MemorySession {
  if (!v || typeof v !== 'object') return false;
  const s = v as MemorySession;
  return (
    ['rnn', 'gru', 'lstm'].includes(s.kind) &&
    Array.isArray(s.items) &&
    [10, 20, 40].includes(s.items.length) &&
    s.items.every(
      (x) => x && Number.isFinite(x.value) && Math.abs(x.value) <= 1 && typeof x.mark === 'boolean',
    ) &&
    within(s.at, 0, s.items.length - 1) &&
    within(s.unit, 0, UNITS - 1) &&
    within(s.back, 2, 40) &&
    Number.isFinite(s.w) &&
    s.w >= 0.5 &&
    s.w <= 1.5 &&
    within(s.bent, 0, 1) &&
    within(s.seed, 0, 4294967295)
  );
}
