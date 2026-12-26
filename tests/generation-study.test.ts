import { describe, it, expect } from 'vitest';
import { makeMarks } from '../src/lib/classic-ml';
import {
  schedule,
  generate,
  noiseIn,
  steered,
  newContest,
  contestRound,
  judge,
} from '../src/lib/generate-lab';
import { encode, filled, decode } from '../src/lib/shape-vae';
import {
  reverseParts,
  progressFrames,
  encodedTrip,
  traceGAN,
  packGAN,
  unpackGAN,
  validGen,
  type GenState,
} from '../src/lib/generation-study';
const marks = makeMarks('moons');
describe('each snapshot is computed by its model', () => {
  it('reproduces every step for three tracked points with two schedules, guidance and both noise settings', () => {
    for (const steps of [3, 10, 40])
      for (const plan of ['even', 'cosine'] as const)
        for (const fresh of [false, true]) {
          const keep = schedule(plan, steps);
          expect(progressFrames(steps, 'out')).toEqual(progressFrames(steps, 'back').reverse());
          const wish = { strength: 1.5, side: 1 as const };
          const all = generate(marks, keep, 7, fresh, wish, 32);
          for (let t = steps; t > 0; t--)
            for (const i of [0, 3, 6]) {
              const p = reverseParts(t, i, keep, fresh, 32, 7)!;
              const at = all[t]![i]!,
                guess = steered(marks, at, keep[t]!, wish).guess,
                noise = noiseIn(at, guess, keep[t]!);
              expect(p.clean ** 2 + p.direction ** 2 + p.sigma ** 2).toBeCloseTo(1, 12);
              if (t === 1 || !fresh) expect(p.sigma).toBe(0);
              for (const j of [0, 1])
                expect(
                  guess[j]! * p.clean + noise[j]! * p.direction + p.noise[j]! * p.sigma,
                ).toBeCloseTo(all[t - 1]![i]![j]!, 11);
            }
        }
    expect(reverseParts(0, 0, [1, 0.5], true, 12)).toBeUndefined();
  });
  it('replays the next Adam update identically after a JSON round trip', () => {
    const a = newContest(17);
    for (let i = 0; i < 12; i++) contestRound(a, marks, 0.004, 0.001);
    const b = unpackGAN(JSON.parse(JSON.stringify(packGAN(a))));
    contestRound(a, marks, 0.004, 0.001);
    contestRound(b, marks, 0.004, 0.001);
    expect(packGAN(a)).toEqual(packGAN(b));
    const { fake, loss } = traceGAN(a, [0.12, -0.16]);
    expect(loss).toBeCloseTo(-Math.log(judge(a, fake)), 12);
  });
  it('decodes intermediate coordinates and both endpoints', () => {
    const source = filled('circle', 4.5),
      to = encode(filled('triangle', 4.5)).middle;
    for (const percent of [0, 25, 50, 75, 100]) {
      const r = encodedTrip(source, 'triangle', 4.5, percent);
      expect(r.from).toEqual(encode(source).middle);
      expect(r.end).toEqual(to);
      expect(r.output).toEqual(r.panels[percent / 25]);
      for (let j = 0; j < 2; j++)
        expect(r.place[j]).toBeCloseTo(
          r.from[j]! * (1 - percent / 100) + (to[j]! * percent) / 100,
          12,
        );
      expect(r.output).toEqual(decode(r.place));
    }
  });
  it('rejects bad dimensions before restoring local state', () => {
    const contest = packGAN(newContest());
    const base: GenState = {
      part: 1,
      marks,
      layout: 'moons',
      tool: 'pick',
      way: 'back',
      steps: 40,
      plan: 'even',
      fresh: true,
      want: 'any',
      strength: 1,
      seed: 32,
      left: 5,
      follow: 4,
      speed: 0.5,
      contest,
      judgeRate: 0.004,
      ganDot: 10,
      size: 4,
      picture: filled('circle', 4),
      pen: 0,
      draws: 12,
      to: 'triangle',
      time: 41,
      showLoss: true,
      magnify: false,
    };
    expect(validGen(base)).toBe(true);
    expect(validGen({ ...base, pixel: 195 })).toBe(true);
    for (const patch of [
      { marks: [{}] },
      { time: 101 },
      { pixel: -1 },
      { pixel: 0.5 },
      { pixel: 196 },
      { contest: { ...contest, rounds: 5 } },
      { contest: { ...contest, forger: { ...contest.forger, p: [1] } } },
      { picture: [0] },
      { speed: 0 },
      { ganDot: 160 },
      { draws: NaN },
    ])
      expect(validGen({ ...base, ...patch })).toBe(false);
  });
});
