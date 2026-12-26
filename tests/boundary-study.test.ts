import { describe, it, expect } from 'vitest';
import {
  layouts,
  makeMarks,
  principal,
  nearest,
  closest,
  marginAt,
  type Mark,
  type Spot,
} from '../src/lib/classic-ml';
import {
  trainBoundaries,
  accuracy,
  methods,
  classify,
  projectionAt,
  freshScores,
  freshSample,
  clusterFrames,
  validClassic,
  regionPaths,
} from '../src/lib/boundary-study';
const setup = { k: 5, depth: 3, border: 'line', strict: 1 } as const;
const points = makeMarks('groups');
describe('four boundaries from the same training dots', () => {
  it('never leaks held-out labels or locations into any decision', () => {
    const fit = trainBoundaries(points, setup)!;
    const alt = trainBoundaries(
      points.filter((p) => !p.test),
      setup,
    )!;
    expect(
      methods.map(
        (m) =>
          accuracy(
            fit[m],
            points.filter((p) => p.test),
          ).right,
      ),
    ).toEqual([30, 29, 25, 30]);
    for (const { x, y } of points)
      for (const m of methods) expect(fit[m].decision([x, y])).toBe(alt[m].decision([x, y]));
    expect(freshScores(fit, 'groups', 1, 0).map((a) => a.right)).toEqual([276, 274, 271, 273]);
    const sample = freshSample('groups', 1, 1);
    expect(sample).toHaveLength(300);
    expect(sample.every((p) => p.test)).toBe(true);
    expect(sample).not.toEqual(freshSample('groups', 1, 2));
  });
  it('preserves distance ties and signed scores even at identical locations', () => {
    const tiny: Mark[] = [0, 1, 0, 1].map((side) => ({
      x: 0,
      y: 0,
      side: side as 0 | 1,
      test: false,
    }));
    expect(trainBoundaries([], setup)).toBeUndefined();
    expect(trainBoundaries(tiny.slice(0, 1), setup)).toBeUndefined();
    const tied = trainBoundaries(tiny, setup)!;
    expect(tied.near.k).toBe(4);
    expect(tied.near.value([0, 0])).toBe(0.5);
    expect(classify(tied.near, [0, 0])).toBe(0);
    expect(trainBoundaries(tiny, { ...setup, k: 1 })!.near.value([0, 0])).toBe(0);
    for (const k of [1, 2, 5, 25])
      for (const layout of layouts) {
        const data = makeMarks(layout);
        const fit = trainBoundaries(data, { ...setup, k, border: 'curve' })!;
        for (const { x, y } of data) {
          const p: Spot = [x, y];
          expect(fit.near.value(p)).toBe(
            nearest(
              data.filter((v) => !v.test),
              p,
              k,
            ).filter((m) => m.side).length / k,
          );
          expect(fit.margin.decision(p)).toBe(marginAt(fit.margin.margin, p));
        }
        for (const key of methods) {
          const { boundary, buckets } = regionPaths(fit[key], 20);
          expect(boundary + buckets.join('')).not.toMatch(/NaN|Infinity|undefined/);
          expect(buckets.filter(Boolean).length).toBeGreaterThan(1);
        }
      }
  });
  it('rejects corrupt cross-locale state', () => {
    const valid = {
      ...setup,
      marks: points,
      method: 'near',
      layout: 'groups',
      at: [0, 0],
      showErrors: false,
      task: 1,
      groups: 2,
      frame: 1,
      seed: 2,
      tool: 'ask',
      draw: 3,
      projection: 90,
      fresh: 1,
      sample: 1,
    };
    expect(validClassic(valid)).toBe(true);
    for (const patch of [
      { at: [1.01, 1] },
      { frame: -1 },
      { marks: [...points, {}] },
      { marks: [...points, ...points, ...points] },
      { projection: '100' },
      { k: 0 },
      { fresh: 2 },
    ])
      expect(validClassic({ ...valid, ...patch })).toBe(false);
  });
});
describe('take away the labels', () => {
  it('keeps the inertia nonincreasing on assignments, moves and empty clusters', () => {
    for (const layout of layouts)
      for (const k of [2, 3, 4, 5]) {
        const data = makeMarks(layout);
        const frames = clusterFrames(
          data,
          data.slice(0, k).map((m) => [m.x, m.y]),
        );
        expect(frames.length).toBeGreaterThan(2);
        let loss = Infinity;
        for (const f of frames.slice(1)) {
          expect(f.loss).toBeLessThanOrEqual(loss + 1e-10);
          loss = f.loss!;
        }
        const end = frames.at(-1)!;
        expect(end.settled).toBe(true);
        expect(end.group).toEqual(data.map((m) => closest(end.centres, m)));
      }
    const e = clusterFrames(points, [
      [0, 0],
      [0, 0],
    ]);
    expect(e[1]!.group?.every((c) => c === 0)).toBe(true);
    expect(e[2]!.centres[1]).toEqual([0, 0]);
  });
  it('accounts for exactly the discarded sample variance, including a partial projection', () => {
    for (const layout of layouts)
      for (const fraction of [0, 0.5, 1]) {
        const data = makeMarks(layout);
        const { way, middle, sizes } = principal(data);
        let moved = 0;
        for (const v of data) {
          const [x, y] = projectionAt(v, middle, way, fraction);
          expect((v.x - x) * way[0] + (v.y - y) * way[1]).toBeCloseTo(0, 12);
          moved += (x - v.x) ** 2 + (y - v.y) ** 2;
        }
        expect(moved).toBeCloseTo((data.length - 1) * sizes[1] * fraction ** 2, 11);
      }
  });
});
