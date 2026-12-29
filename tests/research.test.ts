import { examples } from './paper-examples';
import { describe, it, expect } from 'vitest';
import { inspectResearch, type ResearchManifest } from '../scripts/research-review';
import { research, reviewFor } from '../src/data/research';
import ledger from '../editorial/learning-studio/paper-reviews/manifest.json';
import { sources } from '../src/data/sources';
import short from '../src/data/papers.json';
import type { PaperGuide } from '../src/lib/types';
import { readComparison, comparisonLink, contrast, rangeOf } from '../src/lib/research-comparison';
import { demoFor } from '../src/data/paper-experiments';

describe('Research edition', () => {
  const audit = (items = research, log = ledger as ResearchManifest) =>
    inspectResearch(items, short as PaperGuide[], sources, log);
  it('has a specific scope record, two readable languages and checkable arithmetic', () => {
    expect(audit()).toEqual({ errors: [], count: research.length });
    for (const id of demoFor.keys())
      expect(reviewFor.get(id)?.checks.length, id).toBeGreaterThanOrEqual(2);
  });
  it('excludes broken citations, copied translations and row changes', () => {
    const log = structuredClone(ledger) as ResearchManifest;
    const items = structuredClone(research);
    const first = items[0]!;
    first.next.url = log.items[0]!.original;
    first.checks[0]![1].zh = first.checks[0]![1].en;
    first.comparison.pair = [0, 999];
    log.items[0]!.textSHA256 = 'stale';
    log.items[0]!.contextSHA256 = 'old';
    const errors = audit(items, log);
    expect(errors.count).toEqual(research.length - 1);
    for (const part of [
      'changed text',
      'bibliography',
      'companion paper',
      'answer translation',
      'starting pair',
    ])
      expect(errors.errors.join(' ')).toContain(part);
    expect(audit(items.slice(1), log).errors.join(' ')).toContain('Orphan');
  });
  it('keeps percentage points, negative scores, ties and tiny differences honest', () => {
    for (const { comparison: c } of research) {
      const { min, max, low, high, dots } = rangeOf(c);
      expect(min).toBeLessThanOrEqual(0);
      expect(max).toBeGreaterThanOrEqual(0);
      for (const [i, [, a]] of c.rows.entries()) {
        expect(a >= min && a <= max).toBe(true);
        if (dots) expect(a > low && a < high).toBe(true);
        for (const [j, [, b]] of c.rows.entries()) {
          expect(contrast(c, i, j)).toBeCloseTo(b - a, 7);
          expect(contrast(c, i, j) + contrast(c, j, i)).toBe(0);
        }
      }
    }
    const c = reviewFor.get('attention-all-you-need')!.comparison;
    expect(contrast(c, 0, 2)).toBe(0.9);
    expect(contrast(c, 2, 3)).toBe(0);
    expect(() => contrast(c, -1, 2)).toThrow(RangeError);
    expect(rangeOf(reviewFor.get('proximal-policy-optimization-algorithms')!.comparison).min).toBe(
      -0.39,
    );
  });
  it('does not confuse a zero baseline with zoom, even on a stale link', () => {
    const p = reviewFor.get('attention-all-you-need')!.comparison;
    const href = 'https://example.org/en/papers/attention-all-you-need/?v=9#try';
    const link = comparisonLink(href, { pair: [3, 0], zoom: true });
    expect(link.hash).toBe('#research');
    expect(readComparison(p, link.search)).toEqual({ pair: [3, 0], zoom: true });
    expect(comparisonLink(link.href, null).search).toBe('?v=9');
    for (const key of ['1-6', '2.5-2', '0-1', '2--3', 'NaN', '0x1-4', '1-1-1', 'nine'])
      expect(readComparison(p, '?rows=' + key + '&scale=dots')).toEqual({
        pair: p.pair,
        zoom: false,
      });
    expect(
      readComparison(reviewFor.get('q-learning')!.comparison, '?rows=1-3&scale=dots').zoom,
    ).toBe(false);
  });
  it('recomputes examples separate from benchmark tables', () => {
    const values = (id: string) => reviewFor.get(id)!.comparison.rows.map((row) => row[1]);
    expect(values('learning-representations-back-propagating-errors')).toEqual(
      [0.01, 0.1, 0.5, 0.9, 0.99].map((x) => +(x * (1 - x)).toFixed(4)),
    );
    expect(values('adam-method-stochastic-optimization')).toEqual([
      1,
      ...[0.99, 0.999, 0.9999].map((beta) => +(0.1 / Math.sqrt(1 - beta)).toFixed(3)),
    ]);
    let right = 0,
      prize = 0;
    const visits = Array.from({ length: 3 }, () => {
      right += 0.5 * (0.9 * prize - right);
      prize += 0.5 * (4 - prize);
      return +right.toFixed(2);
    });
    expect(values('q-learning')).toEqual([...visits, 4 * 0.9]);
    expect(
      research
        .filter((rev) => rev.comparison.kind === 'example')
        .map((rev) => rev.id)
        .sort(),
    ).toEqual(
      [
        'learning-representations-back-propagating-errors',
        'adam-method-stochastic-optimization',
        'q-learning',
        ...Object.keys(examples),
      ].sort(),
    );
    for (const [id, expected] of Object.entries(examples)) {
      const { precision } = reviewFor.get(id)!.comparison;
      expect(values(id), id).toEqual(expected.map((n) => Number(n.toFixed(precision))));
    }
  });
  it('links result columns to the correct comparison', () => {
    const score = (id: string) => {
      const c = reviewFor.get(id)!.comparison;
      return contrast(c, ...c.pair);
    };
    expect(score('deep-residual-learning-image-recognition')).toBe(-3.51);
    expect(score('training-compute-optimal-large-language')).toBe(7.6);
    expect(score('evaluating-large-language-models-trained')).toBe(43.5);
    expect(score('direct-preference-optimization')).toBe(0.1);
    expect(score('deepseek-r1')).toBe(15.7);
    expect(score('efficient-memory-management-large-language')).toBe(58.1);
    expect(score('denoising-diffusion-probabilistic-models')).toBe(-10.34);
  });
});
