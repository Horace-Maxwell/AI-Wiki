import { describe, expect, it } from 'vitest';
import {
  curve,
  descend,
  dots,
  error,
  fit,
  hidden,
  lands,
  rateAt,
  walkers,
  type LandName,
} from '../src/lib/descent-lab';
import fixture from './fixtures/descent-lab.json';

describe('walking downhill', () => {
  it('follows the same path as torch.optim', () => {
    for (const land of Object.keys(lands) as LandName[])
      for (const kind of walkers) {
        const path = descend(lands[land], kind, 0.05, 60);
        const want = (fixture.paths as Record<string, number[][]>)[`${land} ${kind}`]!;
        [0, 9, 59].forEach((t, i) =>
          path[t]!.to.forEach((v, k) =>
            expect(v, `${land} ${kind} ${t}`).toBeCloseTo(want[i]![k]!, 6),
          ),
        );
      }
  });
  it('has slopes that match small steps, and bests that are flat', () => {
    for (const land of Object.values(lands)) {
      const h = 1e-6;
      for (const p of [
        [0.4, -0.7],
        [-1.5, 0.3],
      ] as [number, number][]) {
        const s = land.slope(p);
        expect(s[0]).toBeCloseTo(
          (land.f([p[0] + h, p[1]]) - land.f([p[0] - h, p[1]])) / (2 * h),
          5,
        );
        expect(s[1]).toBeCloseTo(
          (land.f([p[0], p[1] + h]) - land.f([p[0], p[1] - h])) / (2 * h),
          5,
        );
      }
      let lowest = Infinity;
      for (let x = -land.reach; x <= land.reach; x += 0.02)
        for (let y = -land.reach; y <= land.reach; y += 0.02)
          lowest = Math.min(lowest, land.f([x, y]));
      for (const b of land.best) {
        expect(Math.hypot(...land.slope(b))).toBeLessThan(0.001);
        expect(land.f(b)).toBeLessThan(lowest + 0.001);
      }
    }
  });
  it('two hollows really catch some methods and not others', () => {
    const end = (w: 'sgd' | 'momentum') => descend(lands.bowls, w, 0.1, 120).at(-1)!.to;
    expect(end('sgd')[0]).toBeLessThan(-1.5);
    expect(Math.hypot(...end('momentum'))).toBeLessThan(0.1);
  });
  it('plans the learning rate', () => {
    expect(rateAt('fall', 1, 0, 100)).toBe(1);
    expect(rateAt('fall', 1, 100, 100)).toBeCloseTo(0, 12);
    expect(rateAt('warm', 1, 0, 100)).toBeCloseTo(0.1, 12);
    expect(rateAt('warm', 1, 9, 100)).toBe(1);
  });
});

describe('keeping weights small', () => {
  it('matches scikit-learn', () => {
    for (const kind of ['square', 'absolute'] as const) {
      const f = fit(fixture.data, kind, 0.01);
      const want = fixture[kind];
      expect(f.b).toBeCloseTo(want.b, 3);
      f.w.forEach((w, i) => expect(w, `${kind} ${i}`).toBeCloseTo(want.w[i]!, 3));
    }
  });
  it('a little pressure helps on fresh dots, and absolute values switch weights off', () => {
    const data = dots(14, 0.25, 2);
    const fresh = Array.from({ length: 200 }, (_, i) => ({
      x: -1 + i / 100,
      y: hidden(-1 + i / 100),
    }));
    const plain = fit(data, 'none', 0);
    const square = fit(data, 'square', 0.01);
    expect(error(plain, data)).toBeLessThan(error(square, data));
    expect(error(square, fresh)).toBeLessThan(error(plain, fresh));
    expect(fit(data, 'absolute', 0.03).w.filter((w) => w === 0).length).toBeGreaterThan(4);
    expect(square.w.every((w) => w !== 0)).toBe(true);
    expect(curve(plain, 0)).toBeTypeOf('number');
  });
});
