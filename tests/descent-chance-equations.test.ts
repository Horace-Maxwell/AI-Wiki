import { it, expect } from 'vitest';
import { renderToString } from 'katex';
import {
  descend,
  lands,
  walkers,
  fit,
  dots,
  error,
  TINY,
  type LandName,
} from '../src/lib/descent-lab';
import { updateMath, scheduleMath, curveMath, lossMath } from '../src/lib/descent-equations';
import { bayesMath, gardenMath, weatherMath } from '../src/lib/chance-equations';
import { follow, move, see, beliefs, garden, type Seen, type Chain } from '../src/lib/chance-lab';
function typeset(model: object) {
  for (const m of Object.values(model))
    if (m && m.rule)
      for (const tex of [m.rule, m.value]) {
        if (/undefined|null|NaN|Infinity/.test(tex)) throw Error(tex);
        renderToString(tex, {
          strict: 'error',
          trust: false,
          throwOnError: true,
          maxExpand: 300,
          maxSize: 15,
        });
      }
}

it('checks the displayed move against both recorded coordinates, with and without noise', () => {
  let updates = 0;
  for (const name of Object.keys(lands) as LandName[]) {
    const land = lands[name];
    typeset(lossMath(name, land.start));
    for (const method of walkers)
      for (const plan of ['same', 'warm', 'fall'] as const)
        for (const noise of [0, 0.4]) {
          const path = descend(land, method, 0.03, 120, noise, plan);
          for (const [i, now] of path.entries())
            for (const j of [0, 1] as const) {
              const m = updateMath(method, now, path[i - 1], i + 1, j);
              if (!i || i === 119) {
                typeset(m);
                typeset(scheduleMath(plan, 0.03, i + 1, 120));
              }
              const raw = (-now.rate * m.top) / (m.acc ? Math.sqrt(m.den) + TINY : 1);
              expect(raw).toBeCloseTo(now.move[j], 11);
              expect(now.at[j] + raw).toBeCloseTo(now.to[j], 11);
              updates++;
            }
        }
  }
  expect(updates).toBe(34560);
}, 20000);

it('charges the right penalty only on the 15 weights, including the numerical stabilizer', () => {
  const data = dots(14, 0.25, 2);
  for (const kind of ['none', 'square', 'absolute'] as const) {
    const model = fit(data, kind, 0.003);
    const worked = curveMath(model, kind, 0.003, error(model, data), 7, 0);
    typeset(worked);
    const penalty = model.w.reduce(
      (a, w) =>
        a +
        (kind === 'square' ? 0.003 : 1e-7) * w * w +
        (kind === 'absolute' ? 0.003 * Math.abs(w) : 0),
      0,
    );
    expect(worked.penalty).toBeCloseTo(penalty, 12);
  }
});

it('conditions only on possible evidence and retains tiny nonzero answers', () => {
  expect(bayesMath({ before: 0, hit: 0.9, alarm: 0 }, true)).toBeUndefined();
  expect(bayesMath({ before: 0.01, hit: 1, alarm: 1 }, false)).toBeUndefined();
  for (const before of [0, 1e-9, 0.01, 0.5, 0.9999999, 1])
    for (const positive of [true, false])
      typeset(bayesMath({ before, hit: 0.9, alarm: 0.1 }, positive)!);
  expect(bayesMath({ before: 0.01, hit: 0.9, alarm: 0.1 }, true)!.share.value).toContain(
    '0.083333',
  );
  expect(gardenMath(0, undefined)).toBeUndefined();
  const b = beliefs(garden(), [undefined, undefined, true, undefined]);
  typeset({ q: gardenMath(b.all, b.yes[1]) });
});

it('matches all 128 weather histories per week, including missing observations', () => {
  for (const c of [
    { first: 0.5, stay: 0.7, umbrella: [0.2, 0.9] },
    { first: 0.95, stay: 0.05, umbrella: [0.95, 0.05] },
  ] as Chain[])
    for (const days of [
      [true, true, false, true, undefined, false, false],
      Array(7).fill(undefined),
      Array(7).fill(true),
    ] as Seen[]) {
      const result = follow(c, days);
      const nums = Array(7).fill(0) as number[];
      let total = 0;
      for (let mask = 0; mask < 128; mask++) {
        const states = days.map((_, t) => ((mask >> t) & 1) as 0 | 1);
        const weight = states.reduce<number>(
          (a, s, t) =>
            a * see(c, s, days[t]) * (t ? move(c, states[t - 1]!, s) : s ? c.first : 1 - c.first),
          1,
        );
        total += weight;
        states.forEach((s, t) => {
          if (s) nums[t]! += weight;
        });
      }
      for (let t = 0; t < days.length; t++) {
        const proof = weatherMath(c, days, t, result);
        typeset(proof);
        const [dry, rain] = proof.weights;
        expect(rain / (dry + rain)).toBeCloseTo(result.now[t]![1], 12);
        expect(proof.massR / (proof.massR + proof.massD)).toBeCloseTo(nums[t]! / total, 12);
        expect(result.later[t]![1]).toBeCloseTo(nums[t]! / total, 12);
      }
    }
});
