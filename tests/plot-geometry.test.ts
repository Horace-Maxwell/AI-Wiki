import { describe, it, expect } from 'vitest';
import {
  chord,
  curveSteps,
  scales,
  microscope,
  sampleLine,
  snapToCurve,
  vectorExtent,
  projectBowl,
  floorGrid,
  bowlSection,
} from '../src/lib/plot-geometry';
import { bowl, curves } from '../src/lib/lesson-math';
import {
  intervals,
  selectInterval,
  topShares,
  probabilityLabel,
  drawMarbles,
  bag,
} from '../src/lib/sampling-strip';
import { followers, pickFrom } from '../src/lib/lesson-llm';
import { softmax, line } from '../src/lib/lesson-nets';
import {
  sales,
  leastSquares,
  leastAbsolute,
  closestDay,
  residualBox,
  turnOptions,
} from '../src/lib/drink-fit';
import { turn, averageMiss } from '../src/lib/one-knob';

describe('data and picture use a single coordinate system', () => {
  it('preserves the direction of both endpoints under uniform magnification', () => {
    const { X, Y, xValue } = scales({ x: [0, 5], y: [0, 25] }, 52, 31, 436, 296);
    expect(xValue(0, 0.1)).toBe(0);
    expect(xValue(690, 0.1)).toBe(5);
    expect(xValue(X(2.4), 0.5)).toBe(2.5);
    for (let x = 0; x <= 4; x += 0.5)
      for (const h of curveSteps) {
        const s = chord(x, h, true, 0);
        expect(s.slope).toBeCloseTo(2 * x + h, 9);
        expect(s.error).toBeCloseTo(h, 9);
        const dx = X(x + h) - X(x),
          dy = Y(s.last) - Y(s.first);
        const { zoom, ax, ay, bx, by } = microscope(dx, dy, 127);
        expect(Math.hypot(bx - ax, by - ay)).toBeCloseTo(127, 2);
        expect((by - ay) / zoom).toBeCloseTo(dy, 2);
        expect((bx - ax) / zoom).toBeCloseTo(dx, 2);
        expect(chord(x, h, false, -2).slope).toBeCloseTo(-2, 10);
      }
  });
  it('keeps exp and log inside the limits, and splits discontinuities', () => {
    expect(snapToCurve('log', -1)).toBe(0.1);
    for (const id of ['exp', 'log', 'square', 'triple', 'line'] as const) {
      const { f, x, y } = curves[id];
      for (const t of x) {
        expect(f(t)).toBeGreaterThanOrEqual(y[0]);
        expect(f(t)).toBeLessThanOrEqual(y[1]);
      }
    }
    expect(
      sampleLine(
        -1,
        1,
        (x) => 1 / x,
        (x) => x,
        (x) => x,
        2,
      ),
    ).toBe('M-1 -1M1 1');
  });
  it('keeps the sum inside a square even at the extremes', () => {
    for (const n of [-5, 0, 3, 5])
      for (const m of [-5, 0, 3, 5]) {
        expect(vectorExtent([n, m], [m, n], true)).toBeGreaterThanOrEqual(Math.abs(m + n));
      }
    expect(vectorExtent([5, -5], [5, -5], true)).toBe(10);
    expect(vectorExtent([5, -5], [5, -5], false)).toBe(6);
  });
  it('rotates the two axes while preserving the height of every section', () => {
    expect(projectBowl(1, 0, 90)).toEqual(projectBowl(0, 1, 0));
    expect(projectBowl(1, 0, -90)).toEqual(projectBowl(0, -1, 0));
    for (let yaw = -180; yaw <= 180; yaw += 15) {
      expect(projectBowl(0, 0, yaw)).toEqual([242, 304]);
      expect(floorGrid(yaw).join('') + bowlSection(3.85, yaw)).not.toMatch(/NaN|Infinity/);
      const [p, q] = projectBowl(2, -1, yaw);
      const [a, b] = projectBowl(2, -1, yaw, 0);
      expect(p).toBe(a);
      expect(b - q).toBeCloseTo(14.05 * bowl.height(2, -1), 2);
    }
  });
});
describe('a draw in [0, 1)', () => {
  it('sends an exact boundary to the following non-empty section', () => {
    const spans = intervals(bag);
    expect([0, 0.49999, 0.5, 0.799999, 0.8, 0.99999].map((u) => selectInterval(spans, u))).toEqual([
      0, 0, 1, 1, 2, 2,
    ]);
    expect(selectInterval(intervals([0, 1, 0, 1, 0]), 0.5)).toBe(3);
    for (const row of [[], [0], [1, -1, 1], [Infinity], [NaN]])
      expect(() => intervals(row)).toThrow();
    for (const u of [-1, NaN, 1]) expect(() => selectInterval(spans, u)).toThrow();
  });
  it('keeps one record for each of the last ten actual balls', () => {
    let i = 0;
    const { counts, recent } = drawMarbles(30, () => ((i++ % 10) + 0.5) / 10);
    expect(counts).toEqual([15, 9, 6]);
    expect(recent.map((x) => x.slot)).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
    expect(recent.map((x) => x.color)).toEqual([0, 0, 0, 0, 0, 1, 1, 1, 2, 2]);
  });
  it('uses exactly the same word counts for the pointer and the word drawn', () => {
    const row = followers('THE cat sat on the mat the cat ran').get('the')!;
    expect(pickFrom(row, () => 0.666)).toBe('cat');
    expect(pickFrom(row, () => 2 / 3)).toBe('mat');
    expect(pickFrom(followers('你好 你好').get('你好')!, () => 0.999)).toBe('你好');
  });
  it('renormalizes without changing label order and keeps extreme probabilities legible', () => {
    const p = softmax([2, 1, 0]);
    expect(p).toEqual(softmax([12, 11, 10]));
    expect(topShares(p, 2)[0]).toBeCloseTo(0.731, 3);
    expect(topShares([0.1, 0.45, 0.45], 1)).toEqual([0, 1, 0]);
    const q = softmax([-3, 1, 5], 0.2);
    expect(topShares(q, 1)).toEqual([0, 0, 1]);
    expect(probabilityLabel(q[0]!)).toContain('e');
    expect(probabilityLabel(q[2]!)).toBe('>0.999');
    expect(probabilityLabel(0)).toBe('0');
    expect(probabilityLabel(1)).toBe('1');
  });
});

describe('five days at the drinks stand', () => {
  it('keeps the original one-knob score and shows the comparisons the learner can repeat', () => {
    for (let n = 0; n <= 40; n++) {
      const k = n / 10;
      const options = turnOptions(k);
      expect(options[1]!.miss).toBeCloseTo(averageMiss(k), 9);
      expect(Math.min(...options.map((o) => o.miss))).toBeCloseTo(averageMiss(turn(k)), 9);
    }
    expect(closestDay(-4)).toBe(0);
    expect(closestDay(19.9)).toBe(2);
    expect(closestDay(40)).toBe(4);
    expect(sales(3).mae).toBeCloseTo(1.6, 10);
    expect(sales(2, 10).mae).toBeCloseTo(10.4, 10);
  });
  it('enumerates the entire two-knob grid and differentiates the two objectives', () => {
    let best = Infinity,
      squared = Infinity,
      selections = 0;
    for (let a = 0; a <= 200; a++)
      for (let b = -100; b <= 200; b++) {
        const fit = sales(a / 50, b / 5);
        if (fit.mae < best - 1e-9) {
          best = fit.mae;
          selections = 0;
        }
        if (Math.abs(fit.mae - best) < 1e-9) selections++;
        squared = Math.min(fit.mse, squared);
      }
    expect(selections).toBe(2);
    expect(sales(leastAbsolute.w, leastAbsolute.b).mae).toBeCloseTo(best, 10);
    expect(best).toBeCloseTo(1.32, 10);
    expect(sales(leastSquares.w, leastSquares.b).mse).toBeCloseTo(squared, 10);
    expect(squared).toBeCloseTo(line.squares(2.98, 0.8), 10);
    expect(squared).toBeCloseTo(2.62, 10);
  });
  it('draws equal-scale squares entirely inside the frame even at the four extreme lines', () => {
    const { X, Y } = scales({ x: [0, 35], y: [-20, 180] }, 52, 31, 436, 296);
    for (const w of [0, 2.98, 4])
      for (const b of [-20, 0.8, 40])
        for (const row of sales(w, b).rows) {
          const box = residualBox(X(row.temp), Y(row.guess), Y(row.cups), 52, 436);
          expect(box.width).toBe(box.height);
          expect(box.x).toBeGreaterThanOrEqual(52);
          expect(box.x + box.width).toBeLessThanOrEqual(488);
          expect(box.y).toBeGreaterThanOrEqual(31);
          expect(box.y + box.height).toBeLessThanOrEqual(327);
        }
  });
});
