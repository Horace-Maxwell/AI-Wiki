import { it, describe, expect } from 'vitest';
import {
  checkParameter,
  singleStep,
  readWeight,
  makeMlp,
  lossPoints,
  bends,
  lossOfLogit,
  changeWeight,
  backward,
} from '../src/lib/backprop-net';
import { validSnapshot, differenceSteps } from '../src/lib/backprop-lab';
describe('Gradient measurements', () => {
  it('agrees with symmetric differences in a smooth neighborhood at every bias and weight', () => {
    for (const f of ['sigmoid', 'relu', 'tanh'] as const) {
      const net = makeMlp(f, 3);
      net.w.forEach((rows, l) =>
        rows.forEach((row, j) => {
          for (let i = -1; i < row.length; i++) {
            const p = { l, j, i: i === -1 ? undefined : i };
            const c = checkParameter(net, [0.6, -0.4], 1, p, 1e-5);
            expect(c.atCorner).toBe(false);
            expect(c.error).toBeLessThan(1e-9);
            expect(readWeight(changeWeight(net, p, 0.412), p)).toBe(0.412);
            expect(net).toEqual(makeMlp(f, 3));
          }
        }),
      );
    }
  });
  it('warns about a ReLU corner instead of grading a false error', () => {
    const net = makeMlp('relu', 3, [1, 1, 1]);
    net.w = [[[1]], [[1]]];
    net.b = [[0], [0]];
    const check = checkParameter(net, [0], 1, { l: 0, j: 0 }, 0.001);
    expect(check.atCorner).toBe(true);
    expect(Math.abs(check.analytic)).toBe(0);
    expect(check.center).toBeLessThan(-0.2);
  });
  it('preserves small positive cross entropy and the derivative near saturation', () => {
    const net = makeMlp('tanh', 3, [1, 1]);
    net.b = [[50]];
    net.w = [[[0]]];
    const a = backward(net, [0], 1);
    expect(a.loss).toBeGreaterThan(0);
    expect(a.dz[0]![0]).toBeLessThan(0);
    expect(backward(net, [0], 0).da[0]![0]).toBeCloseTo(1 + Math.exp(50));
  });
  it('computes stable sigmoid slopes at both tails even if the displayed probability is exactly 1', () => {
    for (const z of [0, 1, 20, 50, 100, 710]) {
      const t = Math.exp(-z);
      expect(bends.sigmoid.slope(z)).toBeGreaterThan(0);
      expect(bends.sigmoid.slope(z)).toBe(bends.sigmoid.slope(-z));
      expect(bends.sigmoid.slope(z) / (t / (1 + t) ** 2)).toBeCloseTo(1, 13);
      expect(lossOfLogit(z, 1)).toBe(lossOfLogit(-z, 0));
      expect(lossOfLogit(z, 0) - lossOfLogit(z, 1)).toBeCloseTo(z, 12);
    }
    expect(lossOfLogit(1e6, 0)).toBe(1e6);
    expect(lossOfLogit(-1e6, 0)).toBe(0);
    const net = makeMlp('sigmoid', 3, [1, 1, 1]);
    net.b = [[50], [0]];
    net.w = [[[0]], [[1]]];
    const pass = backward(net, [1], 1);
    expect(pass.a[1]![0]).toBe(1);
    expect(pass.dz[0]![0]).toBeLessThan(0);
  });
  it('shows the truncation and cancellation regimes of the same central difference', () => {
    const net = makeMlp('tanh', 3);
    const results = differenceSteps.map((h) =>
      checkParameter(net, [0.6, -0.4], 1, { l: 2, j: 0 }, h),
    );
    expect(results[0]!.error / results[1]!.error).toBeGreaterThan(90);
    expect(results[4]!.error).toBeLessThan(results[0]!.error);
    expect(results.at(-1)!.error).toBeGreaterThan(results[4]!.error);
    for (const r of results) expect(Number.isFinite(r.error)).toBe(true);
  });
  it('keeps true training indices, spikes and endpoints, and guards against runaway updates', () => {
    const series = new Array<number>(4001).fill(0.2);
    series[1377] = 100;
    series[1379] = 0.1;
    const points = lossPoints(series);
    expect(points.find((p) => p.step === 1377)?.loss).toBe(100);
    expect(points.find((p) => p.step === 1379)?.loss).toBe(0.1);
    expect(points.at(-1)?.step).toBe(4000);
    expect(points.length).toBeLessThanOrEqual(322);
    expect(lossPoints([])).toEqual([]);
    const bad = makeMlp('relu', 3, [2, 1, 1, 1]);
    bad.w = [[[10, 10]], [[10]], [[10]]];
    expect(singleStep(bad, [{ x: 1, y: 1, side: 0 }], 2)).toBeUndefined();
  });
  it('accepts a named selection, rejects incomplete or malformed locale transfers', () => {
    const s = {
      net: makeMlp('tanh', 3),
      seed: 3,
      pattern: 'ring',
      input: [0.3, 0.7],
      side: 1,
      rate: 0.5,
      count: 2,
      history: [0.3, 0.2],
      selected: 'b-2-0',
      pinned: true,
    };
    expect(validSnapshot(s)).toBe(true);
    for (const delta of differenceSteps) expect(validSnapshot({ ...s, delta })).toBe(true);
    expect(validSnapshot({ ...s, selected: 'w-0-2-1' })).toBe(true);
    for (const diff of [
      { selected: 'w-0-0-2' },
      { selected: 'b-2-1' },
      { count: 1 },
      { net: {} },
      { history: [NaN, 0] },
      { input: [0.3, -2] },
      { side: null },
      { delta: 0 },
      { delta: 0.015 },
    ]) {
      expect(validSnapshot({ ...s, ...diff })).toBe(false);
    }
  });
});
