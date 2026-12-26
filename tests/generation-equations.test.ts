import { expect, it } from 'vitest';
import { renderToString } from 'katex';
import { makeMarks } from '../src/lib/classic-ml';
import {
  CLOUD,
  schedule,
  steered,
  generate,
  newContest,
  softLoss,
  contestRound,
  addNoise,
} from '../src/lib/generate-lab';
import { encode, decode, filled, redrawLoss, SIZE } from '../src/lib/shape-vae';
import { encodedTrip, reverseParts, traceGAN } from '../src/lib/generation-study';
import {
  cloudExample,
  reverseExample,
  forwardExample,
  contestExample,
  travelExample,
  pixelExample,
  priorExample,
  latentOffset,
} from '../src/lib/generation-equations';
const marks = makeMarks('moons');
function check(values: unknown) {
  for (const v of Object.values(values as Record<string, unknown>)) {
    if (!v || typeof v !== 'object' || !('rule' in v) || !('value' in v)) continue;
    for (const expr of [v.rule, v.value]) {
      expect(typeof expr).toBe('string');
      expect(expr).not.toMatch(/NaN|Infinity|undefined/);
      renderToString(String(expr), { throwOnError: true, strict: 'error', trust: false });
    }
  }
}

it('rebuilds the clean estimate by summing every conditional mean, including clouds below the five listed', () => {
  const data = marks.slice(0, 12);
  for (const plan of ['cosine', 'even'] as const) {
    const keep = schedule(plan, 10);
    for (const fresh of [false, true]) {
      const want = { strength: 2.5, side: 1 as const };
      const frames = generate(data, keep, 3, fresh, want, 8);
      for (let t = 1; t <= 10; t++) {
        const k = keep[t]!,
          at = frames[t]![2]!,
          seen = steered(data, at, k, want);
        const calc = data.map((m, i) => cloudExample(k, at, seen, m, i, want.strength));
        const top = Math.max(...calc.map((x) => x.score));
        const norm = calc.reduce((a, x) => a + Math.exp(x.score - top), 0);
        const u = [0, 0];
        calc.forEach(({ score, adjusted }, i) => {
          const w = Math.exp(score - top) / norm;
          expect(w).toBeCloseTo(seen.weights[i]!, 12);
          [0, 1].forEach((j) => (u[j] = u[j]! + w * adjusted[j]!));
        });
        for (const j of [0, 1]) {
          expect(u[j]).toBeCloseTo(seen.plain[j]!, 12);
          expect(Math.sqrt(k) * seen.guess[j]! + Math.sqrt(1 - k) * calc[0]!.noise[j]!).toBeCloseTo(
            at[j]!,
            12,
          );
        }
        const rec = reverseExample(
          k,
          keep[t - 1]!,
          reverseParts(t, 2, keep, fresh, 8, 3)!,
          fresh,
          frames[t - 1]![2]!,
        );
        expect(calc[0]!.variance).toBeCloseTo(1 - k + k * CLOUD * CLOUD, 12);
        if (t === 1 || t === 10) {
          check(rec);
          check(calc[0]);
        }
      }
      for (const k of [1, keep.at(-1)!]) {
        const m = marks[0]!,
          e = [-1.2, 0.3] as const;
        check(forwardExample(k, m, e, addNoise([m.x, m.y], e, k)));
      }
    }
  }
});

it('checks the sign and size of the generator slope with a symmetric difference', () => {
  const c = newContest(12);
  for (let round = 0; round <= 16; round++) {
    const { logit, loss } = traceGAN(c, [0.6, -0.5]);
    const slope = (softLoss(logit + 1e-5) - softLoss(logit - 1e-5)) / 2e-5;
    expect(slope).toBeCloseTo(1 / (1 + Math.exp(-logit)) - 1, 8);
    check(contestExample(logit, loss));
    contestRound(c, marks, 0.001, 0.001);
  }
  for (const l of [-800, 0, 800]) check(contestExample(l, softLoss(l)));
});

it('sums the inspected losses for all pixels at five positions and separates them from the two fixed encoder scores', () => {
  expect(priorExample([0, 0], [1, 1]).kl).toBe(0);
  for (const shape of ['triangle', 'square', 'circle'] as const) {
    const input = filled(shape, 3.5),
      { middle, spread } = encode(input),
      mean = decode(middle);
    const prior = priorExample(middle, spread);
    expect(prior.kl).toBeCloseTo(prior.parts[0]! + prior.parts[1]!, 13);
    check(prior);
    for (const t of [0, 25, 50, 75, 100]) {
      const { place, from, end, output } = encodedTrip(input, 'circle', 4.5, t);
      check({ trip: travelExample(from, end, t), offset: latentOffset(place, middle, spread) });
      const pixels = Array.from({ length: SIZE ** 2 }, (_, i) =>
        pixelExample(input, output, mean, i),
      );
      const one = pixels[0]!;
      expect(pixels.reduce((n, x) => n + x.local, 0)).toBeCloseTo(one.total, 11);
      expect(one.mae).toBeCloseTo(
        input.reduce((s, x, i) => s + Math.abs(x - output[i]!), 0) / 196,
        13,
      );
      expect(one.fixed).toBe(redrawLoss(input, mean));
      expect(one.fixed + 1e-8).toBeGreaterThanOrEqual(one.baseline);
      check(one);
    }
  }
  for (const q of [0, 1, 1 - 1e-15, 1e-40]) check(pixelExample([1], [q], [0.5], 0));
});
