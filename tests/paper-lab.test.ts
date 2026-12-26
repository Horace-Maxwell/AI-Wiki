import { describe, expect, it } from 'vitest';
import * as m from '../src/lib/paper-lab';
import { paperExperiments as demos, demoFor } from '../src/data/paper-experiments';
import papers from '../src/data/papers.json';
import { topicById } from '../src/lib/catalogue';
import { labs } from '../src/data/labs';
import { lessonOrder } from '../src/data/lessons';
import { repairs } from '../src/data/repairs';

describe('Worked examples accompany the paper guides', () => {
  it('finds each paper, bounded defaults, and lesson, article or lab links', () => {
    expect(demoFor.size).toBe(demos.length);
    for (const { paper, min, max, step, initial, path, source } of demos) {
      expect(
        papers.some((p) => p.id === paper),
        paper,
      ).toBe(true);
      expect(initial).toBeGreaterThanOrEqual(min);
      expect(initial).toBeLessThanOrEqual(max);
      expect(step).toBeGreaterThan(0);
      expect((initial - min) / step).toBeCloseTo(Math.round((initial - min) / step));
      expect(new URL(source).protocol).toBe('https:');
      const [type, id] = path.split('/');
      if (type === 'labs')
        expect(
          labs.some((l) => l.id === id),
          path,
        ).toBe(true);
      if (type === 'wiki') expect(topicById.has(id!), path).toBe(true);
      if (type === 'learn')
        expect(
          lessonOrder.some((l) => l.lesson.id === id),
          path,
        ).toBe(true);
      if (path.includes('?task='))
        expect(
          repairs.some((r) => r.id === path.split('?task=')[1]),
          path,
        ).toBe(true);
    }
  });
  it('changes a future score without moving the masked output', () => {
    const a = m.attentionRow(1, false, -4),
      b = m.attentionRow(1, false, 6);
    expect(a.output).toEqual(b.output);
    expect(a.weights.slice(2)).toEqual([0, 0]);
    expect(m.attentionRow(1, true, 6).output).toBeGreaterThan(7.8);
  });
  it('rescales both running sums when the block maximum changes', () => {
    for (let k = 1; k <= 8; k++) {
      const answer = m.blockRead(
        [999, 1002, 0, -1000, 1001, 1003, 1005],
        [1, 3, -1, 7, -5, 9, 2],
        k,
      );
      expect(answer.gap).toBeLessThan(1e-12);
      expect(answer.stages.length).toBe(Math.ceil(7 / k));
    }
    expect(() => m.blockRead([], [], 1)).toThrow();
    expect(() => m.blockRead([1], [2], 0)).toThrow();
  });
  it('preserves the target distribution after speculative rejection and correction', () => {
    for (let n = 0; n <= 100; n++) {
      const d = m.draftAcceptance(n);
      d.output.forEach((x, i) => expect(x).toBeCloseTo(d.p[i]!, 12));
      expect(d.accept).toBeLessThanOrEqual(1);
    }
  });
  it('compares pair losses, clipping direction and per-group advantage', () => {
    expect(m.dpoLoss(0)).toBeCloseTo(Math.log(2));
    expect(m.dpoLoss(-1)).toBeGreaterThan(m.dpoLoss(1));
    expect(m.pairClip(1.5, 1).min).toBe(1.2);
    expect(m.pairClip(1.5, -1).min).toBe(-1.5);
    expect(m.pairClip(0.1, -1).min).toBe(-0.8);
    for (let k = 0; k <= 8; k++) {
      const adv = m.advantage(k);
      expect(adv.reduce((a, b) => a + b, 0)).toBeCloseTo(0);
      expect(adv.reduce((a, b) => a + b * b, 0)).toBeCloseTo(k === 0 || k === 8 ? 0 : 8);
    }
    expect(m.valueUpdate(0.25).next).toBeCloseTo(2.65);
    expect(m.adamFirst(0).next).toBe(1);
    expect(m.adamFirst(0.01).next).toBeCloseTo(0.97, 6);
  });
  it('uses sampling without replacement, degrees with self loops and a fixed compute budget', () => {
    expect(m.scorePass(1)).toBeCloseTo(0.2);
    expect(m.scorePass(2)).toBeCloseTo(1 - 28 / 45);
    expect(m.scorePass(9)).toBe(1);
    expect(m.graphStep(3).updated[1]).toBeCloseTo(1 + 1 / Math.sqrt(6));
    expect(m.lowRank(8)).toMatchObject({ full: 1048576, adapter: 20480 });
    expect(m.trainingBudget(8).tokens).toBe(16);
    expect(m.patches(16)).toEqual({ count: 196, scores: 38809 });
    const p = m.rankLabels(30).probs;
    expect(p[0]).toBeCloseTo(p[1]!);
  });
  it('keeps the rotary dot product unchanged by a common shift', () => {
    for (let d = -6; d <= 6; d++)
      for (let k = 0; k <= 3; k++)
        expect(m.rope(d, k).dot).toBeCloseTo(-Math.sin((d * Math.PI) / 6), 12);
  });
  it('counts completed blocks, selected entries and the separate local view', () => {
    expect(m.hybridCount(0, false)).toMatchObject({ recent: 1, selected: 0, heavy: 0 });
    expect(m.hybridCount(127, false)).toMatchObject({ recent: 128, selected: 31, heavy: 0 });
    expect(m.hybridCount(32768, false)).toMatchObject({
      recent: 128,
      selected: 512,
      short: 8192,
      heavy: 256,
    });
    expect(m.hybridCount(32768, true).selected).toBe(1024);
    expect(m.hybridCount(2048, true).selected).toBe(512);
    expect(m.hybridCount(65536, true).heavy).toBe(512);
  });
  it('shares four positions between successive interior windows, weights each to sum to one', () => {
    for (let i = 0; i <= 2; i++) {
      const v = m.poolingWindow(i, 0);
      expect(v.weights).toEqual(Array(8).fill(0.125));
      expect(v.output).toBe(v.values.reduce((x, y) => x + y, 0) / 8);
      expect(v.start).toBe(i * 4);
      expect(m.poolingWindow(i, 6).weights[7]).toBeGreaterThan(0.97);
    }
  });
});
