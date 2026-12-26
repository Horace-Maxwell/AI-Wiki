import { it, describe, expect } from 'vitest';
import {
  checkParameter,
  singleStep,
  readWeight,
  makeMlp,
  lossPoints,
  changeWeight,
  backward,
} from '../src/lib/backprop-net';
import { validSnapshot } from '../src/lib/backprop-lab';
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
    expect(validSnapshot({ ...s, selected: 'w-0-2-1' })).toBe(true);
    for (const diff of [
      { selected: 'w-0-0-2' },
      { selected: 'b-2-1' },
      { count: 1 },
      { net: {} },
      { history: [NaN, 0] },
      { input: [0.3, -2] },
      { side: null },
    ]) {
      expect(validSnapshot({ ...s, ...diff })).toBe(false);
    }
  });
});
