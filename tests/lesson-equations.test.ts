import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { renderToString } from 'katex';
import { days, averageMiss, turn } from '../src/lib/one-knob';
import { turnOptions, sales } from '../src/lib/drink-fit';
import { oneWeight, sigmoid, softmax, bendyFit } from '../src/lib/lesson-nets';
import {
  backprop,
  convolve,
  maxPool,
  fade,
  xorNet,
  netLoss,
  trainStep,
  dots,
  makeNet,
} from '../src/lib/lesson-nets';
import { trainingTrace } from '../src/lib/training-trace';
import { gradientProbe, hingeRow, tent } from '../src/lib/net-experiments';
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

describe('Network walkthroughs', () => {
  it('checks all switch combinations, the negative tail and the third hinge', () => {
    for (const a of [0, 1])
      for (const b of [0, 1]) {
        const { h1, h2, out } = xorNet(a, b);
        expect(h1).toBe(a + b);
        expect(h2).toBe(a * b);
        expect(out).toBe(a ^ b);
        expect(h1 - h2).toBe(a | b);
      }
    for (let i = 0; i <= 12; i++) {
      const x = i / 2,
        y = x < 1 ? 0 : x < 3 ? x - 1 : 5 - x;
      expect(hingeRow(tent, x, true).sum).toBe(y);
      expect(hingeRow(tent, x, false).sum).toBe(5 - x);
      expect(hingeRow([...tent.slice(0, 2), { height: 1, from: 5 }], x, true).sum).toBe(
        Math.max(0, y),
      );
    }
  });
  it('predicts the finite difference residual and branch slopes on the whole slider grid', () => {
    for (let a = 0; a <= 5; a += 0.5)
      for (let b = 0; b <= 5; b += 0.5) {
        const change = 2 * (2 * a * b - 20);
        const multipliers = [1, 2 * a, b, 2 * b];
        for (const h of [0.1, 0.01, 0.0001]) {
          gradientProbe(a, b, h).forEach(({ slope, estimate }, i) => {
            const v = multipliers[i]!;
            expect(slope).toBe(change * v);
            expect(estimate).toBeCloseTo(change * v + h * v * v, 6);
          });
        }
      }
    expect(backprop(2, 2.99, 4, 20).loss).toBeCloseTo(15.3664, 10);
    expect(backprop(2, 3, 3.99, 20).loss).toBeCloseTo(15.5236, 10);
    const flat = backprop(2, 0, 0, 20);
    expect(flat.loss).toBe(400);
    expect(Math.abs(flat.dW1) + Math.abs(flat.dW2)).toBe(0);
  });
  it('separates the independent validation set from training for both widths', () => {
    for (const [units, fit, check] of [
      [1, 71, 58],
      [8, 120, 115],
    ] as const) {
      const t = trainingTrace('xor', units);
      const last = t.advance(t.start, 3000);
      expect([last.fit.correct, last.check.correct]).toEqual([fit, check]);
      expect(last.fit.loss).toBeCloseTo(units === 1 ? 0.590705697 : 0.017010185, 7);
    }
    expect((1 / 9 + 4 / 9 + 1 / 9) / 4).toBeCloseTo(1 / 6, 10);
  });
  it('takes a gradient step for the mean sigmoid loss in the trainer', () => {
    const net = makeNet(8);
    const points = dots('xor');
    const value = (b: number) => netLoss({ ...net, b }, points);
    const h = 1e-5,
      d = (value(h) - value(-h)) / (2 * h);
    expect(trainStep(net, points, 0.5).b).toBeCloseTo(net.b - 0.5 * d, 8);
  });
  it('checks both signs of the edge, pooling, and influence through eleven steps', () => {
    const kernel = Array.from({ length: 3 }, () => [-1, 0, 1]);
    for (const reverse of [0, 1]) {
      const rows = Array.from({ length: 6 }, () => [0, 0, 0, 1, 1, 1].map((x) => x ^ reverse));
      const top = reverse ? -3 : 3;
      const y = convolve(rows, kernel);
      expect(y).toEqual(Array.from({ length: 4 }, () => [0, top, top, 0]));
      expect(maxPool(y)).toEqual(
        Array.from({ length: 2 }, () => [Math.max(0, top), Math.max(0, top)]),
      );
    }
    for (let i = 0; i <= 10; i++) {
      const k = i / 10;
      expect(fade([1, ...Array(10).fill(0)], k).at(-1)).toBeCloseTo(k ** 10, 10);
      const bits = [1, 0, 0, 1, 0, 1, 0, 1];
      const expanded = bits.map((_, t) =>
        bits.slice(0, t + 1).reduce((s, v, j) => s + v * k ** (t - j), 0),
      );
      fade(bits, k).forEach((value, t) => expect(value).toBeCloseTo(expanded[t]!, 10));
    }
  });
});
