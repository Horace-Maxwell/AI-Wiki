import { describe, expect, it } from 'vitest';
import {
  active,
  bestOf,
  COLS,
  ends,
  learn,
  moves,
  newBandit,
  newLearner,
  outcomes,
  policyValue,
  pull,
  readLayout,
  ROWS,
  softmax,
  solve,
  tryStep,
  actionValue,
  type World,
} from '../src/lib/rl-lab';
import { seeded } from '../src/lib/lesson-nets';

const world = (name: 'bridge' | 'room' | 'empty', extra: Partial<World> = {}): World => ({
  ...readLayout(name),
  slip: 0.2,
  step: -1,
  goal: 10,
  pit: -10,
  discount: 0.9,
  ...extra,
});

describe('planning', () => {
  it('agrees with playing the plan many times', () => {
    const w = world('room');
    const values = solve(w).at(-1)!;
    const pick = (s: number) => bestOf(moves.map((_, a) => actionValue(w, values, s, a)));
    const random = seeded(5);
    let sum = 0;
    const games = 20000;
    for (let g = 0; g < games; g++) {
      let s = w.start;
      let weight = 1;
      for (let i = 0; i < 300 && !ends(w, s); i++) {
        let dice = random();
        const all = outcomes(w, s, pick(s));
        const o = all.find((x) => (dice -= x.chance) < 0) ?? all.at(-1)!;
        sum += weight * o.reward;
        weight *= w.discount;
        s = o.to;
      }
    }
    expect(Math.abs(sum / games - values[w.start]!)).toBeLessThan(0.1);
  });
  it('gives the plain arithmetic answer when nothing slips', () => {
    const w = world('empty', { slip: 0, discount: 1 });
    // Six steps right: 6 × −1 + 10.
    expect(solve(w).at(-1)![w.start]).toBeCloseTo(4, 9);
    expect(outcomes(w, w.start, 1)).toHaveLength(1);
  });
  it('no fixed choice beats the plan, and every layout is complete', () => {
    for (const name of ['bridge', 'room', 'empty'] as const) {
      const w = world(name);
      expect(w.tiles).toHaveLength(COLS * ROWS);
      const best = solve(w).at(-1)!;
      for (let s = 0; s < best.length; s++)
        if (active(w, s))
          for (let a = 0; a < 4; a++)
            expect(actionValue(w, best, s, a)).toBeLessThanOrEqual(best[s]! + 1e-5);
      expect(policyValue(w, () => 1)[w.start]!).toBeLessThan(best[w.start]!);
      for (let a = 0; a < 4; a++)
        expect(outcomes(w, w.start, a).reduce((t, o) => t + o.chance, 0)).toBeCloseTo(1, 12);
    }
  });
});

describe('learning by trying', () => {
  it('Q-learning ends up close to the plan it was never told', () => {
    const w = world('room', { slip: 0 });
    const l = newLearner(w, w.start, 2);
    learn(w, l, w.start, 'q', 0.2, 0.3, 4000);
    const best = solve(w).at(-1)!;
    expect(Math.max(...l.q[w.start]!)).toBeCloseTo(best[w.start]!, 1);
    expect(policyValue(w, (s) => bestOf(l.q[s]!))[w.start]!).toBeCloseTo(best[w.start]!, 6);
  });
  it('moves one number by rate × (target − old)', () => {
    const w = world('room');
    const l = newLearner(w, w.start, 4);
    for (let i = 0; i < 500; i++) {
      const t = tryStep(w, l, w.start, i % 2 ? 'q' : 'sarsa', 0.3, 0.2);
      expect(t.after).toBeCloseTo(t.before + 0.3 * (t.target - t.before), 12);
      if (t.done) expect(t.target).toBe(t.reward);
    }
  });
  it('beside the pits SARSA earns more while learning, as in the textbook cliff example', () => {
    const w = world('bridge', { slip: 0, discount: 1, pit: -100 });
    const late = (rule: 'q' | 'sarsa') => {
      let sum = 0;
      for (let seed = 1; seed <= 10; seed++) {
        const l = newLearner(w, w.start, seed);
        learn(w, l, w.start, rule, 0.3, 0.1, 1500);
        sum += l.returns.slice(-500).reduce((a, b) => a + b) / 500;
      }
      return sum / 10;
    };
    expect(late('sarsa')).toBeGreaterThan(late('q'));
  });
});

describe('policy gradient', () => {
  it('moves preferences along the numerical gradient of the log chance', () => {
    const b = newBandit(3, 3);
    for (let i = 0; i < 30; i++) {
      const r = pull(b, [0.2, 0.5, 0.8], 0.4);
      r.before.forEach((z, j) => {
        const h = 1e-5;
        const at = (d: number) =>
          Math.log(softmax(r.before.map((v, k) => (k === j ? v + d : v)))[r.arm]!);
        const slope = (at(h) - at(-h)) / (2 * h);
        expect(r.after[j]! - z).toBeCloseTo(0.4 * (r.won - r.base) * slope, 6);
      });
    }
  });
  it('usually settles on the best machine', () => {
    let right = 0;
    for (let seed = 1; seed <= 50; seed++) {
      const b = newBandit(3, seed);
      for (let i = 0; i < 1500; i++) pull(b, [0.2, 0.5, 0.8], 0.1);
      if (bestOf(b.prefs) === 2) right++;
    }
    expect(right).toBeGreaterThan(42);
  });
});
