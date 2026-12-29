import { describe, expect, it } from 'vitest';
import { evidenceChecks } from '../src/data/paper-evidence';
import { claimFor } from '../src/lib/paper-claim';
import { reviewFor } from '../src/data/research';
import {
  evidenceRows,
  evidenceTrail,
  evidenceProgram,
  derivation,
} from '../src/lib/paper-portable';
import papers from '../src/data/papers.json' with { type: 'json' };
import type { PaperGuide } from '../src/lib/types';
import { predictions } from '../src/data/paper-predictions';
import { demoFor } from '../src/data/paper-experiments';
import { preparePrediction } from '../src/lib/paper-prediction';
import { contrast } from '../src/lib/research-comparison';
import { chartSources } from '../src/lib/paper-chart-pages';

describe('Evidence checks and source trails', () => {
  it('takes all four Mamba scores from the six-task average, holding model size fixed', () => {
    // Table 3, v1. Pile and LAMBADA perplexities do not enter the mean.
    const scores = [
      [61.7, 52.1, 71.0, 60.5, 28.5, 57.2],
      [64.9, 59.1, 74.2, 65.5, 32.8, 61.5],
      [64.7, 59.3, 74.0, 64.1, 32.9, 59.7],
      [69.2, 66.1, 75.2, 69.7, 36.3, 63.5],
    ];
    const plot = reviewFor.get('mamba')!.comparison;
    const means = scores.map((row) => Number((row.reduce((a, b) => a + b, 0) / 6).toFixed(1)));
    expect(plot.rows.map((row) => row[1])).toEqual(means);
    expect(means).toEqual([55.2, 59.7, 59.1, 63.3]);
    expect(plot.pair).toEqual([0, 1]);
    expect(contrast(plot, 0, 1)).toBe(4.5);
    expect(contrast(plot, 2, 3)).toBe(4.2);
  });

  it('uses physical PDF pages even when figure fonts emit extra form feeds', () => {
    // Independently inspected in the PDF viewer. See source-pages.md.
    const expected = [
      ['mamba', '2312.00752v1', 13, [15, 13, 13, 18]],
      ['truthfulqa', '2109.07958v1', 7, [7, 1, 1]],
      ['diffusion-policy', '2303.04137v5', 9, [1, 9, 4, 13]],
    ] as const;
    for (const [id, version, tablePage, claims] of expected) {
      const p = (papers as unknown as PaperGuide[]).find((p) => p.id === id)!;
      const url = 'https://arxiv.org/pdf/' + version;
      expect(p.url).toBe(url);
      for (const lang of ['en', 'zh'] as const) {
        expect(chartSources(id, url, lang).pages.map((p) => p.href)).toEqual([
          url + '#page=' + tablePage,
        ]);
        expect(evidenceTrail(p, lang).map((p) => p.primary.href)).toEqual(
          claims.map((n) => url + '#page=' + n),
        );
      }
    }
  });

  it('pairs each supported inference with one different, unscored alternative and explanation', () => {
    expect(Object.keys(evidenceChecks).sort()).toEqual([...reviewFor.keys()].sort());
    const sides = [0, 0];
    for (const [id, check] of Object.entries(evidenceChecks)) {
      const a = claimFor(id, check, 'en');
      const b = claimFor(id, check, 'zh');
      expect(a.target, id).toBe(b.target);
      sides[a.target] = sides[a.target]! + 1;
      for (const lang of ['en', 'zh'] as const) {
        const item = claimFor(id, check, lang);
        expect(item.choices[item.target], id).toBe(check.claim[lang]);
        expect(item.choices[1 - item.target], id).toBe(check.overreach[lang]);
        expect(item.choices[1 - item.target], id).not.toBe(check.claim[lang]);
        expect(item.reason.length, id).toBeGreaterThan(lang === 'zh' ? 20 : 45);
      }
      for (const pair of Object.values(check)) {
        expect(pair.en, id).not.toMatch(/\p{Script=Han}/u);
        expect(pair.zh, id).toMatch(/\p{Script=Han}/u);
        expect(pair.en.match(/\d+/g) ?? [], id).toEqual(pair.zh.match(/\d+/g) ?? []);
      }
    }
    expect(Math.min(...sides)).toBeGreaterThan(80);
    for (const lang of ['en', 'zh'] as const) {
      const all = Object.values(evidenceChecks).flatMap((check) => [
        check.claim[lang],
        check.overreach[lang],
        check.why[lang],
      ]);
      expect(new Set(all).size).toBe(all.length);
    }
  });
  it('keeps PDF pages tied to an edition and the evidence separate from the worked dial', () => {
    let sources = 0;
    for (const paper of papers as unknown as PaperGuide[]) {
      const { id } = paper,
        r = reviewFor.get(id)!,
        demo = demoFor.get(id);
      const steps = ['en', 'zh'].map((lang) => evidenceTrail(paper, lang as 'en' | 'zh'));
      const [en, zh] = steps as [(typeof steps)[number], (typeof steps)[number]];
      expect(en.map((e) => e.primary.href)).toEqual(zh.map((e) => e.primary.href));
      expect(en.map((e) => e.other?.href)).toEqual(zh.map((e) => e.other?.href));
      expect(en.map((e) => e.claim)).toEqual([...paper.en.found, paper.en.limits]);
      expect(zh.map((e) => e.claim)).toEqual([...paper.zh.found, paper.zh.limits]);
      expect(en.filter((e) => e.limit)).toHaveLength(1);
      for (const e of en) {
        expect(new URL(e.primary.href).protocol).toBe('https:');
        if (e.other) expect(new URL(e.other.href).protocol).toBe('https:');
        sources++;
      }
      for (const lang of ['en', 'zh'] as const) {
        const table = evidenceRows(r.comparison, lang);
        expect(table.rows.map((e) => e.value)).toEqual(r.comparison.rows.map((e) => e[1]));
        expect(table.gap).toBe(contrast(r.comparison, table.a, table.b));
        expect(evidenceProgram(r, lang)).toContain(table.key);
        expect(table.key).toBe(
          r.comparison.kind === 'reported'
            ? lang === 'en'
              ? 'Reported in the paper'
              : '论文报告值'
            : lang === 'en'
              ? 'Teaching comparison'
              : '教学对照',
        );
        const question = preparePrediction(r, demo, predictions[id]!, lang);
        for (const value of question.values) {
          const calc = derivation(r, demo, lang, value.url);
          if (r.model) expect(calc).toHaveLength(3);
          for (const part of calc) {
            expect(part.title).toBeTruthy();
            expect(part.equations.join(' ')).not.toMatch(/NaN|undefined|@[xab]/);
          }
        }
      }
    }
    expect(sources).toEqual(papers.reduce((s, p) => s + p.where.length, 0));
  });
});
