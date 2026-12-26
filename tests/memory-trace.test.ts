import { it, describe, expect } from 'vitest';
import { run, UNITS, truth, type Item } from '../src/lib/memory-nets';
import { splitCell, sensitivity, spanFor, memorySession } from '../src/lib/memory-trace';
import { seeded } from '../src/lib/lesson-nets';
function examples(length: number): Item[] {
  const u = seeded(length);
  return Array.from({ length }, (_, i) => ({
    value: 2 * u() - 1,
    mark: i === 0 || i === length / 2,
  }));
}
describe('The memory microscope', () => {
  it('reconstructs both units and follows each input derivative through all later cells', () => {
    let tested = 0,
      max = 0;
    for (const n of [10, 20, 40])
      for (const kind of ['rnn', 'gru', 'lstm'] as const) {
        const seq = examples(n),
          original = run(kind, seq);
        original.forEach((step, t) => {
          for (let j = 0; j < UNITS; j++) {
            const cell = splitCell(step, original[t - 1], j, kind);
            expect(cell.retained + cell.proposal).toBeCloseTo(cell.memory, 13);
            expect(
              cell.show === undefined ? cell.memory : cell.show * Math.tanh(cell.memory),
            ).toBeCloseTo(step.h[j]!, 13);
          }
          const h = 1e-5;
          const perturb = (d: number) =>
            run(
              kind,
              seq.map((item, i) => (t === i ? { ...item, value: item.value + d } : item)),
            );
          const hi = perturb(h),
            lo = perturb(-h);
          sensitivity(kind, original, t).forEach((v, i) => {
            if (i < t) expect(v.answer).toBe(0);
            for (const [x, y, z] of [
              [v.answer, hi[i]!.answer, lo[i]!.answer],
              ...v.dc.map((d, j) => [d, hi[i]!.memory[j]!, lo[i]!.memory[j]!]),
              ...v.dh.map((d, j) => [d, hi[i]!.h[j]!, lo[i]!.h[j]!]),
            ]) {
              tested++;
              const err = Math.abs(x! - (y! - z!) / (2 * h));
              max = Math.max(max, err);
            }
          });
        });
      }
    expect(tested).toBe(31500);
    expect(max).toBeLessThan(1e-6);
  });
  it('changes a single gate only at one step and recomputes future answers', () => {
    const items = examples(20);
    const base = run('lstm', items),
      s = 13;
    const altered = run('lstm', items, { step: s, unit: 0, gate: 'show', value: 0 });
    expect(altered.slice(0, s)).toEqual(base.slice(0, s));
    expect(altered[s]!.memory).toEqual(base[s]!.memory);
    expect(Math.abs(altered[s]!.h[0]!)).toBe(0);
    expect(altered[s]!.h[1]).toEqual(base[s]!.h[1]);
    expect(altered[s + 1]!.answer).not.toEqual(base[s + 1]!.answer);
    for (const gr of [0, 1]) {
      const steps = run('gru', items, { step: s, unit: 1, gate: 'keep', value: gr });
      expect(steps[s]!.memory[1]).toBe(gr ? steps[s - 1]!.memory[1] : steps[s]!.parts.new![1]!.out);
    }
    const none = items.map((x) => ({ ...x, mark: false }));
    expect(truth(none)).toEqual(Array(20).fill(0));
  });
  it('keeps the selected column on screen with all 10, 20 and 40-step examples', () => {
    for (const n of [10, 20, 40])
      for (let at = 0; at < n; at++)
        for (let size = 1; size <= 41; size++) {
          const span = spanFor(n, at, size);
          expect(span.start >= 0 && span.end <= n && span.start <= at && at < span.end).toBe(true);
        }
    const x = {
      kind: 'gru',
      unit: 1,
      at: 9,
      items: examples(10),
      seed: 32,
      w: 0.8,
      back: 20,
      bent: 0,
    };
    expect(memorySession(x)).toBe(true);
    for (const v of [
      { unit: 2 },
      { at: 10 },
      { kind: 'cnn' },
      { items: [] },
      { w: Infinity },
      { back: 41 },
    ])
      expect(memorySession({ ...x, ...v })).toBe(false);
  });
});
