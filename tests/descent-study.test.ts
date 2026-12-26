import { it, expect } from 'vitest';
import {
  descend,
  lands,
  walkers,
  type Point,
  KEEP,
  KEEP2,
  TINY,
  KEEP_RMS,
} from '../src/lib/descent-lab';
import {
  distance,
  gap,
  inside,
  perspective,
  readAt,
  readDescent,
  trail,
  overhead,
  plotW,
  plotH,
} from '../src/lib/descent-study';
it('gives every optimizer a stationary starting point at the saddle', () => {
  for (const w of walkers) {
    const path = descend(lands.saddle, w, 0.1, 30, 0, 'same', [0, 0]);
    expect(readAt(path, 30, [0, 0])).toEqual([0, 0]);
  }
  expect(gap(lands.saddle, [0, 0])).toBeCloseTo(0.78125, 12);
  expect(lands.saddle.f([0.1, 0])).toBeCloseTo(-0.004992, 12);
  expect(distance(lands.saddle, [0, 0])).toBeCloseTo(Math.sqrt(3.125), 8);
});
it('keeps projected locations in the viewport and zeroes the minimum', () => {
  for (const land of Object.values(lands)) {
    for (let angle = 1; angle <= 360; angle += 30) {
      const { project, scale, peak, minimum } = perspective(land, angle);
      expect(scale(minimum)).toBe(0);
      expect(scale(peak)).toBeCloseTo(1, 14);
      let clipped = 0;
      for (let i = -20; i <= 20; i++)
        for (let j = -20; j <= 20; j++) {
          const p: Point = [(i * land.reach) / 20, (j * land.reach) / 20];
          const { x, y } = project(p);
          if (!Number.isFinite(x + y) || x < 0 || x > plotW || y < 0 || y > plotH) clipped++;
        }
      expect(clipped).toBe(0);
    }
  }
});
it('matches each displayed update with corrections, epsilons and scheduled rates', () => {
  let n = 0,
    err = 0;
  for (const land of Object.values(lands))
    for (const w of walkers)
      for (const plan of ['warm', 'fall', 'same'] as const) {
        const path = descend(land, w, 0.03, 120, 0.1, plan);
        for (const [k, s] of path.entries()) {
          const old = path[k - 1];
          for (const i of [0, 1] as const) {
            const g = s.slope[i],
              lastM = old?.m[i] ?? 0,
              lastV = old?.v[i] ?? 0;
            const m = KEEP * lastM + (w === 'adam' ? 1 - KEEP : 1) * g;
            const alpha = w === 'rmsprop' ? KEEP_RMS : KEEP2;
            const v = alpha * lastV + (1 - alpha) * g ** 2;
            const update = {
              sgd: g,
              momentum: m,
              nesterov: g + KEEP * m,
              adagrad: g / (Math.sqrt(g * g + lastV) + TINY),
              rmsprop: g / (Math.sqrt(v) + TINY),
              adam: m / (1 - KEEP ** (k + 1)) / (Math.sqrt(v / (1 - KEEP2 ** (k + 1))) + TINY),
            }[w];
            err = Math.max(
              err,
              Math.abs(s.at[i] - s.rate * update - s.to[i]) / (1 + Math.abs(s.to[i])),
            );
            n++;
          }
        }
      }
  expect(n).toBe(17280);
  expect(err).toBeLessThan(1e-12);
});
it('clips off-map segments and waits for the first update to draw', () => {
  const land = lands.bend;
  const path = descend(land, 'sgd', 1, 120);
  expect(path.length).toBeLessThan(120);
  expect(inside(land, readAt(path, 120, land.start))).toBe(false);
  const project = perspective(land, 301).project;
  expect(trail(land, path, 0, project, true)).toBe('');
  expect(trail(land, path, 120, project, true)).not.toMatch(/NaN|Infinity/);
  expect(overhead([0, 0], land)).toEqual({ x: 250, y: 250 });
  expect(overhead([-land.reach, land.reach], land)).toEqual({ x: 0, y: 0 });
});
it('carries a bounded run and its fit to the other language', () => {
  const s = {
    name: 'valley',
    start: [-2, 1],
    look: 'adam',
    shown: ['adam'],
    rate: 0.1,
    plan: 'warm',
    noise: 0.7,
    step: 0,
    angle: 301,
    flat: false,
    speed: 0.5,
    kind: 'none',
    count: 14,
    level: 4,
    dotNoise: 0,
    seed: 7,
    bump: 1,
  };
  expect(readDescent(s)).toEqual(s);
  for (const extra of [
    { step: 121 },
    { shown: [] },
    { name: 'toString' },
    { shown: ['adam', 'a'] },
    { angle: 500 },
    { start: [4.1, 3] },
    { level: 13 },
    { bump: 15 },
    { count: 200000 },
  ])
    expect(readDescent({ ...s, ...extra })).toBeUndefined();
});
