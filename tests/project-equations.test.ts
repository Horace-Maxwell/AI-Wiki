import { describe, it, expect } from 'vitest';
import { renderToString } from 'katex';
import d from '../src/data/project-inputs.json';
import * as lab from '../src/lib/project-lab';
import * as eq from '../src/lib/project-equations';
import { number as n } from '../src/lib/worked';

function check(lines: eq.Calculation) {
  for (const { rule, value } of lines.extra ? [lines.rule, lines.extra] : [lines.rule]) {
    for (const s of [rule, value]) {
      expect(s).not.toMatch(/Infinity|undefined|NaN/);
      renderToString(s, { throwOnError: true, strict: 'error', trust: false });
    }
  }
}

for (const lang of ['en', 'zh'] as const)
  describe(lang + ' project calculations', () => {
    it('counts words and days, separates unknown words from missing evidence and keeps input out of TeX', () => {
      for (const text of [
        '',
        String.raw`\pi_1 % $x^2$ \frac{}{&}`,
        lang === 'en' ? 'free free phone' : '免费 免费 手机',
        Array(25)
          .fill(lang === 'en' ? 'free' : '免费')
          .join(' '),
      ]) {
        const r = lab.spam(text, d['text-classification'][lang]);
        const lines = eq.wordMath(r, Math.max(0, r.rows.length - 1));
        check(lines);
        expect(lines.rule.value).not.toContain('pi_1');
        expect((lines.extra ?? lines.rule).value).toContain(n(r.product));
        for (const weight of [false, true]) {
          const notes = lab.retrieve(d.retrieval[lang], text, weight, 0);
          expect(notes.accepted).toBe(true);
          check(eq.noteMath(notes, 0, weight, 0));
        }
      }
      const sales = d['time-series'][lang];
      for (let i = 0; i < 3; i++) {
        const f = lab.forecast(sales, i);
        for (let day = 0; day < 7; day++) {
          const c = eq.weekMath(f, sales.sales, i, day);
          check(c);
          expect(c.extra!.value).toContain(n(f.future));
          expect(c.rule.value).toContain(n(f.week[day]!.miss));
        }
      }
    });
    it('represents cold starts and exact per-row Hamming counts', () => {
      for (const cold of [true, false])
        for (let stars = 1; stars <= 5; stars++) {
          const r = lab.recommend(d.recommendation[lang], 0, stars, cold),
            e = eq.filmMath(r);
          check(e);
          expect(!e.extra).toBe(cold);
        }
      for (let i = 0; i < 5; i++)
        for (let flips = 0; flips <= 35; flips++) {
          const r = lab.classify(d['image-classification'][lang], i, flips, []),
            e = eq.digitMath(r);
          const lines = e.rule.value;
          const formula = lines.match(/d_\{\d\}&=([\d+]+)\\\\&\\quad\+([\d+]+)/)!;
          expect(lab.total(formula[1]!.split('+').concat(formula[2]!.split('+')).map(Number))).toBe(
            r.distance[r.best],
          );
          if (flips % 7 === 0) check(e);
        }
    });
    it('locates each character in its interval and picks cells from the same saved example as the row sampler', () => {
      for (const back of [1, 2])
        for (const name of lab.generateNames(d['small-language-model'][lang], back)) {
          for (const row of name.trace) {
            const i = row.options.findIndex(([ch]) => row.pick === ch),
              start = lab.total(row.options.slice(0, i).map((o) => o[1]));
            const x = row.u * row.sum;
            expect(x >= start && x < start + row.count).toBe(true);
            const c = eq.characterMath(row);
            expect(c.extra!.value).toContain('[' + start + ',' + (start + row.count) + ')');
            if (row === name.trace.at(-1)) check(c);
          }
        }
      const ds = d.generative[lang];
      for (let i = 0; i < 12; i++) {
        const result = lab.faces(ds, i);
        for (let row = 0; row < 7; row++)
          for (let col = 0; col < 7; col++) {
            const math = eq.faceMath(ds, result, i, row, col);
            expect(math.rule.value).toContain(
              'X&=' + Number(result.independent[row]![col] === '#'),
            );
            const j = result.eligible[row]![ds.rowTape[i]![row]!]!;
            expect(math.extra!.value).toContain('Y&=' + Number(ds.faces[j]![row]![col] === '#'));
            if (row === col && row === i % 7) check(math);
          }
      }
    });
    it('reconstructs the stored last updates to every action and to the final fruit weight', () => {
      for (const hole of [-10, -5, 0])
        for (const walks of [0, 1, 7, 51, 300]) {
          const r = lab.trainRobot(d['reinforcement-learning'][lang], walks, hole);
          for (let s = 0; s < 20; s++) {
            r.last[s]!.forEach((step, action) => {
              const expected = step?.value ?? 0;
              expect(expected).toBe(r.table[s]![action]);
              if (step) {
                expect(step.old * 0.8 + 0.2 * (step.reward + 0.9 * step.future)).toBeCloseTo(
                  expected,
                  12,
                );
                expect(step.next).toBe(
                  lab.advanceRobot(d['reinforcement-learning'][lang].plan, s, action),
                );
              }
            });
          }
          for (const s of r.route) check(eq.robotMath(r, s));
        }
      for (let i = 0; i <= 200; i++) {
        const f = lab.fruit(d.tabular[lang], i),
          l = f.last;
        if (l) expect(l.before + 0.02 * (l.target - l.p) * l.x).toBe(f.w);
        else expect(i).toBe(0);
        if (i % 10 === 0) check(eq.mangoMath(f, 8, 5));
      }
    });
    it('keeps the simulated effect distinct from the observed gap and sums only the extreme bars', () => {
      for (const coin of [true, false])
        for (const size of [0, 1])
          for (let e = 0; e <= 2; e += 0.25) {
            const row = lab.school(d.causal[lang], size, coin, e)[0]!,
              m = eq.schoolMath(row, e);
            expect(m.extra!.value).toContain(n(row.gap! - e));
            if (e === 0 || e === 2) check(m);
          }
      for (let i = 0; i < 11; i++) {
        const stats = lab.matchStats(d.reproduction[lang], i);
        for (const entry of stats.distribution) {
          const calc = eq.matchMath(stats, entry.a);
          expect(entry.extreme).toBe(Math.abs(entry.b - entry.a) >= Math.abs(stats.a - stats.b));
          expect(calc.rule.value).toContain(n(entry.p, 6));
          if ([0, stats.a, 20].includes(entry.a)) check(calc);
        }
        expect(stats.tail).toBeCloseTo(
          1 - lab.total(stats.distribution.filter((v) => !v.extreme).map((v) => v.p)),
          13,
        );
      }
    });
    it('exposes the actual rounding decision, with no inference for invalid inputs', () => {
      const q = lab.service('{"soft":5,"smell":4.99}', true, lang === 'zh');
      if (!q.ok) throw Error(q.why);
      expect(q.rawP).toBeLessThan(0.5);
      expect(q.p).toBe(0.5);
      const m = eq.serviceMath(q)!;
      expect(m.extra!.value).toContain('0.50');
      check(m);
      expect(eq.serviceMath(lab.service('{"soft":"5"}', false, false))).toBeUndefined();
    });
  });
