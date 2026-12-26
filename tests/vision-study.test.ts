import { describe, expect, it } from 'vitest';
import { grid, recognise, samples, at, convolve } from '../src/lib/shape-cnn';
import {
  heat,
  coverAt,
  region,
  selectStage,
  sweepOcclusion,
  occlusion,
  peak,
  view,
  isVisionState,
  restorePicture,
  stages,
  type Pick,
  type Stage,
} from '../src/lib/vision-study';

describe('Feature windows in the trained drawing lab', () => {
  it('keeps the aperture aligned, including the last pixel and channel of each stage', () => {
    const g = samples[2]!,
      s = recognise(g);
    for (const stage of Object.keys(view) as Stage[]) {
      const side = s[stage][0]!.size;
      const p = { stage, map: s[stage].length - 1, r: side - 1, c: side - 1 };
      const r = region(p)!;
      expect(r.r + r.width).toBe(22);
      expect(r.c + r.width).toBe(22);
      const masked = {
        size: 22,
        v: g.v.map((v, i) => (Math.floor(i / 22) >= r.r && i % 22 >= r.c ? v : 1 - v)),
      };
      const changed = recognise(masked);
      expect(changed[stage].map((m) => m.v.at(-1))).toEqual(s[stage].map((m) => m.v.at(-1)));
      for (const which of stages) {
        const dest = selectStage(which, p, s);
        if (dest.stage === 'score') expect(dest.map).toBe(2);
        else {
          const field = region(dest)!;
          expect(field.c + field.width).toBeLessThanOrEqual(22);
          expect(field.r + field.width).toBeLessThanOrEqual(22);
          expect(dest.map).toBeLessThan(s[dest.stage].length);
        }
      }
    }
    expect(peak(grid(2))).toEqual({ r: 0, c: 0 });
  });
  it('recomputes the entire network while retaining the input', () => {
    const pic = samples[2]!,
      before = pic.v.slice(),
      s = recognise(pic);
    const pick: Pick = { stage: 'maps1', map: 3, r: 16, c: 9 };
    const result = occlusion(pic, pick, s)!;
    expect(result.original).toBeCloseTo(1.318, 9);
    expect(result.value).toBe(0);
    expect(result.delta[2]).toBeCloseTo(-0.031479867, 8);
    expect(occlusion(pic, { ...pick, stage: 'score' }, s)).toBe(undefined);
    const sweeps = sweepOcclusion(pic);
    expect(sweeps.length).toBe(25);
    expect(sweeps.every((a) => Math.abs(a.change.reduce((x, y) => x + y, 0)) < 1e-10)).toBe(true);
    const worst = sweeps.reduce((a, b) => (a.change[2]! < b.change[2]! ? a : b));
    expect(worst.row).toBe(16);
    expect(worst.col).toBe(4);
    expect(worst.change[2]).toBeCloseTo(-55.63313421, 7);
    expect(worst.shares[3]).toBeCloseTo(0.51536289, 7);
    expect(pic.v).toEqual(before);
    const white = grid(22);
    white.v.fill(1);
    for (let i = 0; i < 25; i++) {
      const { row, col, out } = coverAt(white, i);
      expect(row).toBe(Math.floor(i / 5) * 4);
      expect(col).toBe((i % 5) * 4);
      expect(out.v.filter((x) => !x)).toHaveLength(36);
    }
  });
  it('checks every filter position across all 27 scan settings and valid colors', () => {
    const g = samples[2]!,
      a = [-1, 0.1, 1, -1, 0, 0.7, -0.1, 0, 1];
    for (const stride of [1, 2, 3])
      for (const padding of [0, 1, 2])
        for (const dilation of [1, 2, 3]) {
          const result = convolve(g, a, { stride, padding, dilation });
          for (let i = 0; i < result.v.length; i++) {
            const r = Math.floor(i / result.size) * stride,
              c = (i % result.size) * stride;
            const v = a.reduce(
              (s, x, j) =>
                s +
                x *
                  at(
                    g,
                    r + Math.floor(j / 3) * dilation - padding,
                    c + (j % 3) * dilation - padding,
                  ),
              0,
            );
            expect(result.v[i]).toBeCloseTo(v, 12);
          }
        }
    for (const n of [-10, 0, 0.25, 0.5, 0.75, 1, 100])
      expect(heat(n, 1).every((v) => Number.isInteger(v) && v >= 0 && v <= 255)).toBe(true);
  });
  it('rejects corrupt or invalid pixels and inaccessible indices on language change', () => {
    const state = {
      ink: Array.from(samples[1]!.v),
      pick: { stage: 'pool2', map: 7, r: 3, c: 3 },
      tool: 'pen',
      kernel: new Array(9).fill(1),
      padding: 2,
      stride: 1,
      dilation: 1,
      out: [23, 23],
    };
    expect(isVisionState(state)).toBe(true);
    if (isVisionState(state)) expect(restorePicture(state)).toEqual(samples[1]);
    for (const m of [
      { ink: [] },
      { pick: { ...state.pick, c: 4 } },
      { out: [-1, 0] },
      { stride: 0 },
      { dilation: 10 },
      { kernel: ['a'] },
    ])
      expect(isVisionState({ ...state, ...m })).toBe(false);
  });
});
