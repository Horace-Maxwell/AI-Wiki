import { describe, it, expect } from 'vitest';
import { research } from '../src/data/research';
import { chartRecipes } from '../src/data/paper-chart-recipes';
import { chartWork } from '../src/lib/paper-chart-work';
import { chartSources } from '../src/lib/paper-chart-pages';
import chartPages from '../src/data/paper-chart-pages.json';
import papers from '../src/data/papers.json';

describe('paper chart audit', () => {
  it('separates 148 sourced charts from 52 derived tables in both languages', () => {
    const published = research.filter((r) => r.comparison.kind === 'reported');
    const illustrative = research.filter((r) => r.comparison.kind === 'example');
    expect(published).toHaveLength(148);
    expect(illustrative).toHaveLength(52);
    expect(Object.keys(chartPages).sort()).toEqual(published.map((r) => r.id).sort());
    expect(Object.keys(chartRecipes).sort()).toEqual(illustrative.map((r) => r.id).sort());
    let derived = 0,
      pages = 0,
      printed = 0;
    for (const r of research) {
      const { id, comparison } = r;
      const edition = r.fullText ?? papers.find((p) => p.id === id)!.url;
      const en = chartSources(id, edition, 'en');
      const zh = chartSources(id, edition, 'zh');
      expect(en.pages.map((c) => c.href)).toEqual(zh.pages.map((c) => c.href));
      expect(en.note?.match(/\d+/g)).toEqual(zh.note?.match(/\d+/g));
      const a = chartWork(r, 'en'),
        b = chartWork(r, 'zh');
      if (comparison.kind === 'reported') {
        expect(a).toBeUndefined();
        expect(b).toBeUndefined();
        for (const [i, c] of en.pages.entries()) {
          expect(c.page).toBeGreaterThan(0);
          expect(c.href).toBe(edition + '#page=' + c.page);
          expect(zh.pages[i]!.label).toContain('第 ' + c.page + ' 页');
          expect(c.label).toContain('p. ' + c.page);
        }
        printed += comparison.rows.length;
        pages += en.pages.length;
      } else {
        expect(en).toEqual({ pages: [] });
        expect(zh).toEqual({ pages: [] });
        expect(a!.note).not.toMatch(/\p{Script=Han}/u);
        expect(b!.note).toMatch(/\p{Script=Han}/u);
        expect(a!.note.match(/\d+/g) ?? [], id).toEqual(b!.note.match(/\d+/g) ?? []);
        expect(a!.rows).toHaveLength(comparison.rows.length);
        expect(a!.rows).toEqual(b!.rows);
        expect(a!.rule).toEqual(b!.rule);
        expect(a!.code).toContain('values = ');
        for (const html of a!.rows) {
          expect(html).toMatch(/<math\b/);
          expect(html).not.toMatch(/katex-error|NaN|Infinity|undefined|@/);
        }
        derived += a!.rows.length;
      }
    }
    expect({ pages, printed, derived }).toEqual({ pages: 151, printed: 519, derived: 224 });
  });
});
