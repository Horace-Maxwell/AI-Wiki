import { it, expect } from 'vitest';
import { garden, type Chain, type Seen } from '../src/lib/chance-lab';
import {
  cohort,
  gardenChanges,
  weatherTrace,
  readSession,
  displayChance,
} from '../src/lib/chance-study';

const check = { before: 0.01, hit: 0.9, alarm: 0.1 };
const chain: Chain = { first: 0.5, stay: 0.7, umbrella: [0.2, 0.9] };
const split = [false, true, false, true, false, false, false];
it('keeps a rounded count distinct from its exact posterior', () => {
  const c = cohort(check, true);
  expect(c.groups).toEqual([9, 1, 99, 891]);
  expect(c.selected).toBe(108);
  expect(c.exact.after).toBeCloseTo(1 / 12, 14);
  expect(cohort(check, false).exact.after).toBeCloseTo(1 / 892, 14);
  const rare = cohort({ ...check, before: 0.00001, alarm: 0 }, true);
  expect(rare.selected).toBe(0);
  expect(rare.exact.after).toBe(1);
  expect(rare.expected[0]).toBeCloseTo(0.009, 14);
  expect(displayChance(2e-12, 3)).toBe('2.00e-12');
  expect(displayChance(1 - 1e-13, 3)).toBe('> 0.999');
});
it('marks an impossible observation as undefined', () => {
  for (const p of [0, 1]) {
    const c = cohort({ ...check, hit: p, alarm: p }, !p);
    expect(c.exact.after).toBeUndefined();
    expect(c.selected).toBe(0);
  }
});
it('accounts for every person across prevalence and result changes', () => {
  for (let i = 0; i <= 200; i++) {
    const a = cohort({ ...check, before: i / 200 }, true),
      b = cohort({ ...check, before: i / 200 }, false);
    expect(a.selected + b.selected).toBe(1000);
    expect(a.counts.filter((k) => a.live[k]).length).toBe(a.selected);
    expect(a.groups.reduce((a, b) => a + b)).toBe(1000);
  }
});
it('measures how much a second clue explains away', () => {
  const r = gardenChanges(garden(), [undefined, undefined, true, true], 1);
  expect(r.base).toBeCloseTo(0.38, 12);
  expect(r.alt[3]!.absent).toBeCloseTo(0.3444 / 0.5944, 12);
  expect(r.alt[3]!.delta).toBeLessThan(0);
  const blocked = gardenChanges(garden(), [true, undefined, true, true], 1);
  expect(blocked.alt[3]!.delta).toBeCloseTo(0, 14);
});
function bruteForce(c: Chain, days: Seen) {
  const list = Array.from({ length: 2 ** days.length }, (_, i) => {
    const seq = days.map((_, j) => ((i >> j) & 1) as 0 | 1);
    const mass = seq.reduce((pos, s, j) => {
      const p = j === 0 ? (s ? c.first : 1 - c.first) : s === seq[j - 1] ? c.stay : 1 - c.stay;
      const u = days[j] === undefined ? 1 : days[j] ? c.umbrella[s] : 1 - c.umbrella[s];
      return pos * p * u;
    }, 1 as number);
    return { seq, mass };
  });
  const total = list.reduce((s, r) => s + r.mass, 0);
  const modes = days.map(
    (_, i) => +(list.reduce((s, r) => s + (r.seq[i] ? r.mass : 0), 0) > total / 2),
  );
  const local = list.find((r) => r.seq.join() === modes.join())!;
  return {
    total,
    modes,
    local: local.mass / total,
    best: Math.max(...list.map((r) => r.mass)) / total,
  };
}
it('finds a whole week that differs from picking the most probable days', () => {
  const w = weatherTrace(chain, split);
  expect(w.modes.join('')).toBe('0101000');
  expect(w.path.story.join('')).toBe('0000000');
  expect(w.posterior).toBeCloseTo(0.17941714466927866, 13);
  expect(w.local).toBeCloseTo(0.12256933425397117, 13);
});
it('matches enumeration of 128 weather sequences for each of 128 possible observation patterns and a missing report', () => {
  for (let i = 0; i <= 128; i++) {
    const days =
      i === 128
        ? [true, undefined, false, false, undefined, true, true]
        : split.map((_, j) => !!((i >> j) & 1));
    const a = bruteForce(chain, days),
      b = weatherTrace(chain, days);
    expect(b.match).toBeCloseTo(a.total, 14);
    expect(b.posterior).toBeCloseTo(a.best, 12);
    expect(b.local).toBeCloseTo(a.local, 12);
    expect(b.modes).toEqual(a.modes);
  }
});
it('restores missing observations and uses the model’s own graph', () => {
  const raw = {
    part: 1,
    stage: 0,
    ...check,
    tests: 1,
    positive: false,
    ask: 2,
    filter: true,
    net: garden(),
    draws: 200,
    seed: 1,
    chain,
    day: 4,
    seen: [null, null, true, false],
    days: [null, ...split.slice(1)],
  };
  raw.net[1]!.parents = [3];
  expect(readSession(raw)?.days[0]).toBeUndefined();
  expect(readSession(raw)?.seen).toEqual([undefined, undefined, true, false]);
  expect(readSession(raw)?.net[1]!.parents).toEqual([0]);
  for (const extra of [
    { days: [] },
    { net: [null] },
    { draws: 1e8 },
    { seen: 4 },
    { before: -0.3 },
    { day: 7 },
    { chain: { ...chain, first: NaN } },
  ])
    expect(readSession({ ...raw, ...extra })).toBeUndefined();
});
