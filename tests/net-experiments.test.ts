import { describe, it, expect } from 'vitest';
import {
  hingePlot,
  hingeRow,
  tent,
  gradientProbe,
  updateBoth,
  tracePoint,
  hardestPoint,
} from '../src/lib/net-experiments';
import { trainingTrace } from '../src/lib/training-trace';
import { xorNet, sigmoid, netLoss, runNet } from '../src/lib/lesson-nets';

describe('what the network pictures compute', () => {
  it('evaluates the lesson’s tent at each input and distinguishes a straight-line composition', () => {
    expect(Array.from({ length: 7 }, (_, x) => hingeRow(tent, x, true).sum)).toEqual([
      0, 0, 1, 2, 1, 0, -1,
    ]);
    expect(Array.from({ length: 7 }, (_, x) => hingeRow(tent, x, false).sum)).toEqual([
      5, 4, 3, 2, 1, 0, -1,
    ]);
    expect(hingeRow(tent, 0, true).cells[0]!.after).toBe(0);
  });
  it('contains the total and individual pieces on the same scale even at the extremes', () => {
    for (const from of [0, 0.5, 3, 5.5, 6])
      for (const a of [-3, 0, 3])
        for (const b of [-3, 0, 3])
          for (const c of [-3, 0, 3]) {
            const pieces = [
              { from, height: a },
              { from: 6 - from, height: b },
              { from, height: c },
            ];
            for (const bend of [true, false]) {
              const { points, y } = hingePlot(pieces, bend);
              const values = Array.from({ length: 61 }, (_, i) =>
                hingeRow(pieces, i / 10, bend),
              ).flatMap((row) => [row.sum, ...row.cells.map((n) => n.value)]);
              expect(points.map((p) => p.x)).toContain(from);
              expect(y[0]).toBeLessThanOrEqual(Math.min(...values));
              expect(y[1]).toBeGreaterThanOrEqual(Math.max(...values));
            }
          }
  });
  it('checks the four truth-table rows and their hidden units', () => {
    expect([0, 1, 2, 3].map((i) => xorNet(i >> 1, i & 1))).toEqual([
      { h1: 0, h2: 0, out: 0 },
      { h1: 1, h2: 0, out: 1 },
      { h1: 1, h2: 0, out: 1 },
      { h1: 2, h2: 1, out: 0 },
    ]);
  });
  it('recovers the exact forward-difference error for all slider positions', () => {
    for (let w1 = 0; w1 <= 5; w1 += 0.5)
      for (let w2 = 0; w2 <= 5; w2 += 0.5)
        for (const e of [0.1, 0.01, 0.0001]) {
          const gains = [1, 2 * w1, w2, 2 * w2];
          gradientProbe(w1, w2, e).forEach(({ slope, estimate }, i) => {
            expect(estimate - slope).toBeCloseTo(e * gains[i]! ** 2, 6);
          });
        }
  });
  it('changes both weights simultaneously, including when zero gradient does not imply zero loss', () => {
    const r = updateBoth(3, 4, 0.005);
    expect(r.left).toBeCloseTo(2.68, 9);
    expect(r.right).toBeCloseTo(3.76, 9);
    expect(r.next.loss).toBeCloseTo(0.1536 ** 2, 8);
    expect(updateBoth(3, 4, 0.05).next.loss).toBeGreaterThan(16);
    expect(updateBoth(2.5, 4, 0.05).next.loss).toBe(0);
    expect(updateBoth(0, 0, 0.001).next.loss).toBe(400);
  });
});

it('decomposes the actual fit and validation logits and selects the largest per-point loss', () => {
  for (const shape of ['halves', 'ring', 'xor'] as const) {
    const trace = trainingTrace(shape, 8);
    for (const { net } of [trace.start, trace.advance(trace.start, 120)])
      for (const data of [trace.fit, trace.check]) {
        const loss = data.map((p) => netLoss(net, [p]));
        const max = hardestPoint(net, data);
        expect(loss[max]).toBe(Math.max(...loss));
        for (const point of data) {
          const traced = tracePoint(net, point);
          expect(sigmoid(traced.logit)).toBeCloseTo(runNet(net, point.x, point.y).out, 12);
          expect(traced.loss).toBeCloseTo(netLoss(net, [point]), 13);
        }
      }
  }
});
