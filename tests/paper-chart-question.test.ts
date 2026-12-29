import { describe, expect, it } from 'vitest';
import { research, reviewFor } from '../src/data/research';
import tasks from '../src/data/paper-chart-questions.json';
import { chartQuestion } from '../src/lib/paper-chart-question';
import { contrast } from '../src/lib/research-comparison';
import cells from '../editorial/learning-studio/paper-reviews/chart-cells.json';
import { createHash } from 'node:crypto';

const numbers = (s: string) => s.match(/\d+(?:,\d{3})*(?:\.\d+)?/g) ?? [];
describe('Reading reported figures in both languages', () => {
  it('provides a unique question, source hint and worked answer for each reported chart', () => {
    const reported = research.filter((r) => r.comparison.kind === 'reported');
    expect(Object.keys(tasks).sort()).toEqual(reported.map((r) => r.id).sort());
    expect(Object.keys(tasks)).toHaveLength(148);
    expect(cells.items).toHaveLength(148);
    expect(new Set(cells.items.map((c) => c.id)).size).toEqual(148);
    for (const key of ['find', 'ask', 'why'] as const)
      for (const lang of ['en', 'zh'] as const)
        expect(
          new Set(Object.values(tasks).map((t) => t[key][lang])).size,
          key + ' ' + lang,
        ).toEqual(148);
    let count = 0;
    for (const r of research) {
      const plot = r.comparison;
      const en = chartQuestion(r, 'en'),
        zh = chartQuestion(r, 'zh');
      if (plot.kind === 'example') {
        expect(en).toBeUndefined();
        expect(zh).toBeUndefined();
        continue;
      }
      if (!en || !zh) throw Error(r.id);
      const c = cells.items.find((c) => c.id === r.id)!;
      expect(c.values, r.id).toEqual(plot.rows.map((row) => row[1]));
      expect(c.exerciseSHA256, r.id).toBe(
        createHash('sha256')
          .update(JSON.stringify([plot, tasks[r.id as keyof typeof tasks]]))
          .digest('hex'),
      );
      count += c.values.length;
      for (const key of ['find', 'ask', 'why'] as const) {
        expect(en[key]).not.toMatch(/\p{Script=Han}/u);
        expect(zh[key]).toMatch(/\p{Script=Han}/u);
        expect(numbers(zh[key]), r.id + ' ' + key).toEqual(numbers(en[key]));
      }
      expect(en.ask).toMatch(/\?$/);
      expect(zh.ask).toMatch(/？$/);
      expect(en.pair).toEqual(zh.pair);
      expect(en.pair[0]).not.toEqual(en.pair[1]);
      expect(en.tex).toEqual(zh.tex);
      expect(en.tex.split('=').pop()).toEqual(contrast(plot, ...en.pair).toFixed(plot.precision));
      expect(en.rows.map((r) => r.printed)).toEqual(zh.rows.map((r) => r.printed));
      expect(en.formula).toMatch(/<math /);
      expect(zh.formula).toEqual(en.formula);
      for (const row of zh.rows) expect(row.name).toBe(plot.rows[row.index]![0].zh);
      if (plot.unit === '%') expect([en.unit, zh.unit]).toEqual(['percentage points', '个百分点']);
    }
    expect(count).toEqual(519);
  });
  it('preserves significant zeros and ties and rejects an orphaned exercise', () => {
    const check = (id: string) => chartQuestion(reviewFor.get(id)!, 'en')!;
    expect(check('attention-all-you-need').tex).toBe('25.8-25.8=0.0');
    expect(check('mamba').tex).toBe('63.3-59.1=4.2');
    const item = reviewFor.get('mamba')!;
    expect(() => chartQuestion({ ...item, id: 'unknown' }, 'zh')).toThrow('Missing chart exercise');
    expect(() =>
      chartQuestion({ ...item, comparison: { ...item.comparison, rows: [] } }, 'en'),
    ).toThrow();
    expect(() =>
      chartQuestion({ ...item, comparison: { ...item.comparison, kind: 'example' } }, 'en'),
    ).toThrow();
  });
});
