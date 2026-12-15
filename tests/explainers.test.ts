import { describe, expect, it } from 'vitest';
import reference from './fixtures/shape-cnn.json';
import torchPass from './fixtures/backprop-net.json';
import {
  backward,
  correct,
  makeMlp,
  meanLoss,
  move,
  slopes,
  START,
  type Bend,
} from '../src/lib/backprop-net';
import { showFine } from '../src/lib/lesson-math';
import { dots } from '../src/lib/lesson-nets';
import { convolve, grid, outSize, recognise, samples } from '../src/lib/shape-cnn';

describe('convolution explainer', () => {
  it('matches PyTorch on test drawings', () => {
    reference.pictures.forEach((p, i) => {
      const { scores } = recognise({ size: 22, v: Float64Array.from(p) });
      scores.forEach((s, n) => expect(s).toBeCloseTo(reference.logits[i]![n]!, 3));
    });
  });
  it('names its own sample drawings', () => {
    samples.forEach((s, n) => {
      const { shares } = recognise(s);
      expect(shares.indexOf(Math.max(...shares))).toBe(n);
    });
  });
  it('follows the output size formula', () => {
    for (const stride of [1, 2, 3])
      for (const padding of [0, 1, 2])
        for (const dilation of [1, 2]) {
          const s = { stride, padding, dilation };
          let count = 0;
          for (let r = -padding; r + 2 * dilation < 22 + padding; r += stride) count++;
          expect(outSize(22, 3, s)).toBe(count);
          expect(convolve(grid(22), Array(9).fill(1), s).size).toBe(count);
        }
  });
});

describe('backpropagation explainer', () => {
  it('matches PyTorch autograd for every slope', () => {
    for (const c of torchPass) {
      const pass = backward({ bend: c.bend as Bend, w: c.w, b: c.b }, c.input, c.side);
      expect(pass.loss).toBeCloseTo(c.loss, 8);
      c.dw.forEach((rows, l) =>
        rows.forEach((row, j) => {
          expect(pass.dz[l]![j]!).toBeCloseTo(c.db[l]![j]!, 8);
          row.forEach((g, i) => expect(pass.dw[l]![j]![i]!).toBeCloseTo(g, 8));
        }),
      );
      c.da.forEach((row, l) => row.forEach((g, j) => expect(pass.da[l]![j]!).toBeCloseTo(g, 7)));
    }
  });
  it('learns every pattern from the starting weights', () => {
    for (const shape of ['halves', 'xor', 'ring'] as const) {
      const data = dots(shape, 60);
      let net = makeMlp('tanh', START);
      const before = meanLoss(net, data);
      for (let i = 0; i < 3000; i++) net = move(net, slopes(net, data), 0.5);
      expect(meanLoss(net, data)).toBeLessThan(before);
      expect(correct(net, data), shape).toBeGreaterThanOrEqual(57);
    }
  });
});

it('shows small numbers without rounding them to 0', () => {
  expect([0.0042, -0.00027, 0.05, 0.5, 1.2345, 0, 3e-8].map((v) => showFine(v))).toEqual([
    '0.0042',
    '−0.00027',
    '0.05',
    '0.5',
    '1.23',
    '0',
    '0.00000003',
  ]);
});
