import { describe, expect, it } from 'vitest';
import { renderToString } from 'katex';
import { paths, pathStops } from '../src/data/paths';
import { readingQuestions } from '../src/data/path-questions';
import { challenges, finish, scenarioText } from '../src/data/trails';
import {
  changes,
  trailEquation,
  prices,
  mean,
  rankAt,
  newVersion,
  scaled,
  avgChange,
  bellman,
  slope,
  explainChange,
} from '../src/lib/path-practice';
import { emptyProgress, parseProgress } from '../src/lib/progress';

describe('reading routes', () => {
  it('has a question for every distinct reading and a task at every stage', () => {
    const ids = paths.flatMap((a) => a.stages.flatMap((b) => b.topics));
    expect(ids.length).toBe(49);
    expect(Object.keys(readingQuestions).sort()).toEqual([...new Set(ids)].sort());
    expect(Object.keys(finish).sort()).toEqual(paths.map((a) => a.id).sort());
    for (const q of Object.values(readingQuestions)) {
      expect(q.en.endsWith('?')).toBe(true);
      expect(q.zh.endsWith('？')).toBe(true);
    }
    expect(pathStops.map((s) => s.id)).toEqual(Object.keys(challenges));
    expect(Object.keys(changes)).toEqual(Object.values(challenges).map((q) => q.scene));
  });
  it('checks all answers using the worked cases, without treating an example as a source', () => {
    expect(Object.values(challenges).map((c) => c.answer)).toEqual([
      1, 2, 0, 1, 2, 0, 1, 0, 2, 2, 1, 0,
    ]);
    for (const c of Object.values(challenges)) {
      for (const l of ['en', 'zh'] as const) {
        expect(c.prompt[l]).toBeTruthy();
        expect(c.aim[l]).toBeTruthy();
        expect(scenarioText[c.scene][l]).toBeTruthy();
        expect(new Set(c.choices.map((a) => a.feedback[l])).size).toBe(3);
        expect(new Set(c.choices.map((a) => a.label[l])).size).toBe(3);
        expect(c.choices.every((a) => a.feedback[l].length > 12)).toBe(true);
      }
      expect(c.sources.length).toBeGreaterThan(0);
      expect(c.sources.every(([, s]) => new URL(s).protocol === 'https:')).toBe(true);
    }
  });
  it('can evaluate every slider tick, both languages', () => {
    for (const { scene } of Object.values(challenges)) {
      const [lo, hi, step, start] = changes[scene];
      expect(start).toBeGreaterThanOrEqual(lo);
      expect(start).toBeLessThanOrEqual(hi);
      for (let j = 0; j <= Math.round((hi - lo) / step); j++) {
        const x = +(lo + step * j).toFixed(5);
        const math = trailEquation(scene, x, false);
        if (['hours', 'validation', 'proposal'].includes(scene)) expect(math).toBeUndefined();
        else {
          const cn = trailEquation(scene, x, true)!;
          expect(cn.label).toMatch(/[\u3400-\u9FFF]/);
          for (const field of ['rule', 'value'] as const) {
            const tex = math![field];
            expect(tex).toBe(cn[field]);
            expect(tex).not.toMatch(/undefined|NaN|Infinity/);
            expect(renderToString(tex, { strict: 'error', trust: false })).toContain('annotation');
          }
        }
        for (const zh of [true, false]) {
          const s = explainChange(scene, x, zh);
          expect(s.length).toBeGreaterThan(8);
          expect(s).not.toMatch(/undefined|NaN|Infinity/);
        }
      }
    }
  });
  it('keeps old backups exact and rejects malformed path scores', () => {
    const old = emptyProgress();
    expect(parseProgress(old)).toEqual(old);
    const extended = {
      ...old,
      pathChecks: { 'foundations-1': false, 'engineering-2': true },
      checkpoints: { python: true },
    };
    expect(parseProgress(extended)).toEqual(extended);
    for (const bad of [[], null, { 'x/1': false }, { python: 'true' }, true])
      expect(() => parseProgress({ ...extended, pathChecks: bad })).toThrow();
  });
  it('multiplies the row by the selected column and sums both paths', () => {
    expect(prices(2)).toEqual([13, 14]);
    for (let i = 1; i <= 6; i++) expect(prices(i)).toEqual([2 * i + 9, 4 * i + 6]);
    for (let i = 0; i <= 16; i++) expect(slope(i / 4)).toBeCloseTo(i / 2 - 3, 9);
  });
  it('keeps the action target fixed while varying the learning rate', () => {
    for (let i = 0; i <= 10; i++)
      expect(bellman(i / 10)).toBeCloseTo((1 - i / 10) * 2 + (i / 10) * 4);
  });
  it('distinguishes a leaked average from the training average', () => {
    expect(mean()).toBe(4);
    expect(10 - mean(10)).toBe(4.5);
    expect(mean(20)).toBe(8);
    expect(10 - mean()).toBe(6);
  });
  it('accounts for every document prefix and both denominators', () => {
    [1, 1, 2, 3, 3, 4, 5, 6].forEach((count, i) => {
      const r = rankAt(i + 1);
      expect(r.p).toBeCloseTo((count * 100) / (i + 1));
      expect(r.r).toBeCloseTo((count * 100) / 6);
    });
    expect(rankAt(4)).toEqual({ p: 75, r: 50, count: 3 });
  });
  it('conserves requests as exposure grows from one to fifty percent', () => {
    expect(newVersion(1)).toEqual({ requests: 100, failed: 20, pooled: 0.2 });
    for (let k = 1; k <= 50; k++) {
      const { requests, failed, pooled } = newVersion(k);
      expect(failed / requests).toBeCloseTo(0.2);
      expect(pooled).toBeCloseTo(k / 5);
    }
  });
  it('scales by the square root and compares runs within seeds', () => {
    expect(scaled(4)).toBe(2);
    for (let k = 1; k <= 16; k++) expect(scaled(k) * k).toBeCloseTo(8);
    expect([1, 2, 3].map(avgChange)).toEqual([2, 0.5, 1]);
    expect(explainChange('shift', 89, false)).toContain('short');
    expect(explainChange('shift', 90, true)).toContain('达标');
  });
});
