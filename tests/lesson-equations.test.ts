import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { renderToString } from 'katex';
import { days, averageMiss, turn } from '../src/lib/one-knob';
import { turnOptions, sales } from '../src/lib/drink-fit';
import { oneWeight, sigmoid, softmax, bendyFit } from '../src/lib/lesson-nets';
import { texNumber } from '../src/components/lesson/Formula';
import { lessonOrder } from '../src/data/lessons';

const displays = (lang: string, id: string) => {
  const source = readFileSync('src/content/lessons/' + lang + '/' + id + '.mdx', 'utf8');
  return [...source.matchAll(/^\$\$([\s\S]*?)\$\$$/gm)].map((m) => m[1]!.trim());
};
describe('Visible course equations', () => {
  it('renders matching TeX, numbers and symbols in both editions', () => {
    const neutral = (tex: string) =>
      tex
        .replace(/\\(?:text|mathrm)\{[^{}]+\}/g, '')
        .replace(/\\quad\(?([ab]=\d)\)?/g, '\\quad$1')
        .replace(/\s/g, '');
    for (const {
      lesson: { id },
    } of lessonOrder) {
      const en = displays('en', id),
        zh = displays('zh', id);
      expect(zh.map(neutral), id).toEqual(en.map(neutral));
      for (const tex of [...en, ...zh]) {
        expect(
          renderToString(tex, {
            trust: false,
            throwOnError: true,
            displayMode: true,
            strict: 'ignore',
          }),
          id,
        ).toContain('application/x-tex');
      }
    }
  });
  it('keeps signs, powers and small numbers readable', () => {
    expect(texNumber(-0.0002, 2)).toBe('0');
    expect(texNumber(-1.5678, 2, true)).toBe('(-1.57)');
    expect(texNumber(1.25e-7, 10)).toBe('1.25\\times 10^{-7}');
    expect(() => texNumber(NaN)).toThrow();
  });
  it('makes the five-day search converge on both grids without leaving the dial', () => {
    for (const step of [0.1, 0.01] as const) {
      const count = 4 / step;
      const best = step === 0.1 ? 3 : 3.03;
      expect(averageMiss(best)).toBeCloseTo(step === 0.1 ? 1.6 : 1.48, 9);
      for (let i = 0; i <= count; i++) {
        const w = (i / count) * 4,
          next = turn(w, step);
        const guesses = turnOptions(w, step).filter((r) => r.knob >= 0 && r.knob <= 4);
        expect(averageMiss(next)).toBeCloseTo(Math.min(...guesses.map((r) => r.miss)), 10);
        expect(next).toBeGreaterThanOrEqual(0);
        expect(next).toBeLessThanOrEqual(4);
        if (Math.abs(w - best) < 1e-9) expect(next).toBeCloseTo(best, 8);
        else expect(Math.abs(next - best)).toBeLessThan(Math.abs(w - best));
      }
    }
  });
  it('expands the squared chain and verifies finite increments for every selectable value', () => {
    for (let i = -6; i <= 6; i++)
      for (const h of [1, 0.1, 0.01, 0.001]) {
        const x = i / 2,
          inner = 3 * x;
        const height = (t: number) => (3 * t) ** 2;
        expect((height(x + h) - height(x)) / h).toBeCloseTo(3 * 2 * inner + 9 * h, 8);
      }
    expect(((4 * 2.001) ** 2 - 8 ** 2) / 0.001).toBeCloseTo(64.016);
    expect(((3 * 2.0001) ** 2 - 36) / 0.0001).toBeCloseTo(36.0009, 7);
  });
  it('can verify the intercept and slope without reading the fitted parameters', () => {
    const sum = (xs: number[]) => xs.reduce((a, b) => a + b, 0);
    const mx = sum(days.map((d) => d.temp)) / 5,
      my = sum(days.map((d) => d.cups)) / 5;
    const top = sum(days.map((d) => (d.temp - mx) * (d.cups - my)));
    const bottom = sum(days.map((d) => (d.temp - mx) ** 2));
    const w = top / bottom,
      b = my - w * mx;
    expect([mx, my, bottom]).toEqual([20, 60.4, 250]);
    expect(top).toBeCloseTo(745);
    expect(w).toBeCloseTo(2.98);
    expect(b).toBeCloseTo(0.8);
    expect(sales(w, b).mse).toBeCloseTo(2.62);
    expect(sales(w, b).mae).toBeCloseTo(1.52);
    expect(sales(3, 0).mse).toBeCloseTo(2.8);
    expect(sales(2.96, 2.2).mae).toBeCloseTo(1.32);
  });
  it('tracks the gradient step relative to the exact minimizer', () => {
    for (const start of [0, 2])
      for (const rate of [0.001, 0.003, 0.0002]) {
        let w = start;
        const center = 2714 / 900;
        for (let i = 0; i < 6; i++) {
          const slope = oneWeight.slope(w);
          expect(slope).toBeCloseTo(900 * w - 2714, 8);
          const next = w - rate * slope;
          expect(next - center).toBeCloseTo((1 - rate * 900) * (w - center), 10);
          w = next;
        }
      }
  });
  it('checks binary derivatives and all three softmax losses independently', () => {
    for (const y of [0, 1])
      for (const x of [-6, -2, 0, 2, 6]) {
        const loss = (s: number) => Math.log1p(Math.exp(s)) - s * y;
        const h = 1e-5;
        expect((loss(x + h) - loss(x - h)) / (2 * h)).toBeCloseTo(sigmoid(x) - y, 8);
      }
    const first = softmax([2, 1, 0], 1),
      shift = softmax([12, 11, 10], 1);
    for (const [i, p] of first.entries()) {
      expect(p).toBeCloseTo(shift[i]!, 12);
      expect(-Math.log(p)).toBeCloseTo(0.40760596444 + i, 9);
    }
  });
  it('recomputes the degree-by-degree comparison from the stand days', () => {
    const actual = [1, 2, 3, 4, 5, 6].map(bendyFit);
    expect(actual.map((f) => +f.train.toFixed(2))).toEqual([4.33, 4.08, 4.08, 3.03, 3.03, 0]);
    expect(actual.map((f) => +f.test.toFixed(2))).toEqual([2.51, 2.51, 2.56, 2.61, 2.85, 9.13]);
    expect(actual[0]!.f(10)).toBeCloseTo(32.61);
    expect(actual[5]!.f(10)).toBeCloseTo(13.77);
  });
});
