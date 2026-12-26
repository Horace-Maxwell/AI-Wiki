import { expect, it } from 'vitest';
import { renderToString } from 'katex';
import { paperExperiments, demoFor } from '../src/data/paper-experiments';
import * as m from '../src/lib/paper-lab';
import {
  paperSolution,
  paperStart,
  paperModeCount,
  paperFocusCount,
  readTile,
  recoverPaper,
  sampleScores,
  sampleValues,
} from '../src/lib/paper-equations';
import { noisy, shape } from '../src/lib/question-math';
import { number as f } from '../src/lib/worked';

it('renders every paper calculation at every selectable value, mode and point using strict KaTeX', () => {
  let settings = 0,
    lines = 0;
  const distinct = new Set<string>();
  for (const ex of paperExperiments) {
    const { kind, min, max, step } = ex;
    const start = paperStart(ex);
    expect(recoverPaper(ex, start)).toEqual(start);
    expect(recoverPaper(ex, { value: NaN, mode: 45, focus: 0 })).toEqual(start);
    expect(recoverPaper(ex, { value: min + step / 2, mode: 2, focus: 0 })).toEqual(start);
    for (let j = 0; j <= Math.round((max - min) / step); j++) {
      const value = Number((min + j * step).toFixed(8));
      for (let mode = 0; mode < paperModeCount(kind); mode++)
        for (let focus = 0; focus < paperFocusCount(kind, value); focus++) {
          const state = { value, mode, focus };
          expect(recoverPaper(ex, state)).toEqual(state);
          const steps = paperSolution(kind, value, mode, focus);
          settings++;
          expect(steps.length).toBeGreaterThan(0);
          for (const item of steps) {
            lines++;
            expect(item.en.length).toBeGreaterThan(0);
            expect(item.zh.length).toBeGreaterThan(0);
            for (const tex of [item.rule, item.value]) {
              expect(tex).not.toMatch(/undefined|Infinity|NaN|\\text\{/);
              if (!distinct.has(tex)) {
                renderToString(tex, {
                  throwOnError: true,
                  trust: false,
                  strict: 'error',
                  maxExpand: 300,
                });
                distinct.add(tex);
              }
            }
          }
        }
    }
  }
  console.log({ settings, lines, distinct: distinct.size });
}, 20000);

it('tracks partial tiled attention against dense softmax including a short final tile', () => {
  for (let w = 1; w <= 8; w++)
    for (let i = 0; i < Math.ceil(8 / w); i++) {
      const { scale, now, before, add, weighted } = readTile(w, i);
      const end = now.start + now.width;
      const denom = sampleScores.slice(0, end).reduce((s, x) => s + Math.exp(x), 0);
      const avg = sampleValues
        .slice(0, end)
        .reduce((s, x, j) => s + (x * Math.exp(sampleScores[j]!)) / denom, 0);
      expect(now.output).toBeCloseTo(avg, 13);
      expect(now.total).toBeCloseTo((before?.total ?? 0) * scale + add, 13);
      expect(now.weighted).toBeCloseTo((before?.weighted ?? 0) * scale + weighted, 13);
      expect(paperSolution('flash', w, 0, i)[1]!.value).toContain(f(avg));
    }
  const demo = demoFor.get('flashattention')!;
  expect(recoverPaper(demo, { value: 8, mode: 1, focus: 5 })).toEqual({
    value: 8,
    mode: 0,
    focus: 0,
  });
});
it('masking cuts both future contributions without changing either visible score', () => {
  for (let v = -4; v <= 6; v += 0.25) {
    for (const mode of [0, 1]) {
      const r = m.attentionRow(1, mode === 1, v);
      const x = r.weights.map((a, i) => a * r.values[i]!);
      if (!mode) expect(x.slice(2)).toEqual([-0, 0]);
      expect(x.reduce((a, b) => a + b, 0)).toBeCloseTo(r.output, 12);
      for (const [i, part] of x.entries()) {
        const val = paperSolution('attention', v, mode, i)[1]!.value;
        expect(val).toContain(f(part));
        expect(val).toContain(f(r.output));
      }
    }
  }
});
it('matches three independent forms of the rotary score, noise mixture and speculative correction', () => {
  for (let d = -6; d <= 6; d++)
    for (let m0 = 0; m0 < 4; m0++) {
      const r = m.rope(d, m0);
      expect(r.dot).toBeCloseTo(-Math.sin((d * Math.PI) / 6), 13);
    }
  const noise = noisy(1);
  for (let k = 0; k <= 20; k++) {
    const t = k / 20,
      actual = noisy(t);
    for (let i = 0; i < 81; i++) {
      const y = shape[i]! * Math.sqrt(1 - t) + noise[i]! * Math.sqrt(t);
      expect(actual[i]).toBeCloseTo(y, 13);
      expect(paperSolution('diffuse', t, 0, i)[1]!.value).toContain(f(y));
    }
    const r = m.draftAcceptance(k * 5);
    const variation = 0.5 * r.q.reduce((a, x, i) => a + Math.abs(x - r.p[i]!), 0);
    expect(r.accept).toBeCloseTo(1 - variation, 13);
    expect(variation).toBeGreaterThan(0);
    for (let i = 0; i < 3; i++) expect(r.output[i]).toBeCloseTo(r.p[i]!, 13);
  }
});
it('uses population variance, zero spread and a no-replacement sample explicitly', () => {
  for (let k = 0; k <= 8; k++) {
    const adv = m.advantage(k);
    expect(adv.reduce((s, v) => s + v, 0)).toBeCloseTo(0, 12);
    expect(adv.reduce((s, v) => s + v * v, 0)).toBeCloseTo(!k || k === 8 ? 0 : 8, 12);
  }
  for (let k = 1; k <= 10; k++)
    expect(m.scorePass(k)).toBeCloseTo(1 - ((10 - k) * (9 - k)) / 90, 12);
});
