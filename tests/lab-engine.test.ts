import { describe, it, expect } from 'vitest';
import { runLab, bayes, softmax } from '../src/lib/lab-engine';
import { labs } from '../src/data/labs';
describe('teaching computations', () => {
  it('normalizes huge logits without overflow', () => {
    const p = softmax([10000, 10000]);
    expect(p).toEqual([0.5, 0.5]);
    expect(() => softmax([1], 0)).toThrow();
  });
  it('accounts for the base rate and impossible evidence', () => {
    expect(bayes(0.01, 0.9, 0.05)).toBeCloseTo(2 / 13, 12);
    expect(bayes(0.1, 0.9, 0.05)).toBeCloseTo(2 / 3, 12);
    expect(() => bayes(0, 0.9, 0)).toThrow();
  });
  it('preserves projection geometry', () => {
    const r = runLab('projection', 0, 2);
    expect(r.stats[0].value).toBeCloseTo(2);
    expect(r.stats[1].value).toBeCloseTo(2);
  });
  it('finds the shortest empty-grid path', () => {
    const r = runLab('search', 0, 1);
    expect(r.stats[0].value).toBe(10);
    expect(runLab('search', 0, 0).stats[0].value).toBe(10);
  });
  it('does not change minimax under reversed traversal', () => {
    for (const score of [-10, 0, 10])
      expect(runLab('minimax', score, 0).stats[0].value).toBe(
        runLab('minimax', score, 1).stats[0].value,
      );
  });
  it('derives contradiction only in inconsistent example clauses', () => {
    expect(runLab('resolution', 1, 8).stats[0].value).toBe('yes');
    expect(runLab('resolution', 3, 8).stats[0].value).toBe('no');
  });
  it('propagates unequal domains', () => {
    expect(runLab('constraints', 1, 2).matrix).toEqual([
      [1, 0, 0],
      [0, 0, 1],
      [0, 1, 0],
    ]);
  });
  it('computes a perfect binary tree split', () => {
    const r = runLab('decision-tree', 4.5, -1);
    expect(r.stats[0].value).toBe(0.5);
    expect(r.stats[1].value).toBe(0);
  });
  it('matches a chain-rule gradient against finite differences', () => {
    expect(Number(runLab('backprop', 0.5, 2).stats[2].value)).toBeLessThan(1e-8);
  });
  it('keeps attention rows normalized and outputs within value bounds', () => {
    const r = runLab('attention', 1, 0);
    for (const row of r.matrix!) expect(row.reduce((s, v) => s + v, 0)).toBeCloseTo(1, 12);
    expect(Number(r.stats[1].value)).toBeGreaterThan(0);
    expect(Number(r.stats[1].value)).toBeLessThan(1);
  });
  it('reduces entropy to zero at top-k one', () => {
    expect(runLab('sampling', 1, 1).matrix).toEqual([[1, 0, 0, 0, 0, 0]]);
    expect(runLab('sampling', 1, 1).stats[0].value).toBeCloseTo(0);
  });
  it('removes confounding without changing the true effect', () => {
    const r = runLab('causal', 0.8, 4);
    expect(r.stats[0].value).toBeCloseTo(4.4);
    expect(r.stats[1].value).toBe(2);
  });
  it('counts relevant results and handles empty retrieval', () => {
    const r = runLab('retrieval', 0, 10);
    expect(r.stats[0].value).toBe(0.5);
    expect(r.stats[1].value).toBe(1);
    expect(runLab('retrieval', 1, 10).stats.map((s) => s.value)).toEqual([0, 0, 0]);
  });
  it.each(labs.map((l) => [l.id, l] as const))(
    '%s has deterministic finite default and boundary outputs',
    (_, lab) => {
      for (const [a, b] of [
        [lab.a.value, lab.b.value],
        [lab.a.min, lab.b.min],
        [lab.a.max, lab.b.max],
      ]) {
        const r = runLab(lab.id, a, b);
        expect(r).toEqual(runLab(lab.id, a, b));
        const ns = [
          ...(r.points ?? []).flatMap((p) => [p.x, p.y]),
          ...(r.line ?? []).flatMap((p) => [p.x, p.y]),
          ...(r.matrix?.flat() ?? []),
          ...r.stats.flatMap((s) => (typeof s.value === 'number' ? [s.value] : [])),
        ];
        expect(ns.every(Number.isFinite)).toBe(true);
      }
    },
  );
});
