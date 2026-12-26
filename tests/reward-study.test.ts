import { describe, it, expect } from 'vitest';
import {
  readLayout,
  COLS,
  active,
  solve,
  actionValue,
  outcomes,
  land,
  tryStep,
  newLearner,
  learn,
  pull,
  newBandit,
  type World,
} from '../src/lib/rl-lab';
import {
  components,
  rooms,
  displayPolicy,
  pairedHistory,
  compareTargets,
  validRewards,
  replayRewards,
  runOp,
  runArm,
  type RLState,
} from '../src/lib/reward-study';
const room: World = {
  ...readLayout('room'),
  slip: 0.2,
  step: -1,
  goal: 10,
  pit: -10,
  discount: 0.9,
};
const example: RLState = {
  world: room,
  mode: 'q',
  sweeps: 3,
  dir: 0,
  looking: 25,
  tool: 'look',
  odds: [0.3, 0.5, 0.7],
  armSeed: 3,
  armTime: -1,
  nextChoice: -1,
  showDetails: false,
  rate: 0.2,
  speed: 0.2,
  explore: 0.2,
  ops: [
    [100, 0.2, 0.2],
    [0, 0.3, 0.1],
  ],
  pulls: [
    [100, 0.2],
    [1, 0.5],
  ],
};
describe('the grid, the learner and the arm history', () => {
  it('shows an exact Bellman backup, including blocked and terminal moves', () => {
    for (const map of rooms)
      for (const slip of [0, 0.2, 0.6]) {
        const w = { ...room, ...readLayout(map), slip };
        const learner = newLearner(w, w.start);
        const trace = solve(w);
        for (const k of [1, 3, trace.length - 1]) {
          const before = trace[k - 1]!;
          for (let s = 0; s < w.tiles.length; s++) {
            const best = displayPolicy(w, s, before, k, learner, 'plan');
            if (!active(w, s)) {
              expect(best).toBeUndefined();
              continue;
            }
            for (let a = 0; a < 4; a++) {
              const parts = components(w, before, s, a);
              const Q = parts.reduce((n, p) => n + p.term, 0);
              expect(parts.reduce((n, p) => n + p.chance, 0)).toBeCloseTo(1, 12);
              expect(Q).toBeCloseTo(actionValue(w, before, s, a), 12);
              if (a === best) expect(Q).toBeCloseTo(trace[k]![s]!, 10);
            }
          }
        }
      }
    const output = components(room, solve(room)[2]!, 25, 1);
    expect(output.map((x) => x.to)).toEqual([26, 25 + COLS, 25 - COLS]);
    expect(output.reduce((v, x) => v + x.term, 0)).toBeCloseTo(3.568, 3);
  });
  it('records an invisible slip and a true step-limit cutoff', () => {
    const w = { ...room, slip: 0.6 };
    const l = newLearner(w, w.start);
    l.a = 2;
    l.steps = 199;
    l.q[l.s] = [1, 2, 3, 4];
    l.random = () => 0.55;
    const path = tryStep(w, l, w.start, 'q', 0.2, 0.2);
    expect(path.s).toBe(path.to);
    expect(land(w, path.s, path.a)).toBe(path.to);
    expect(path.actual).not.toBe(path.a);
    expect(path.cutoff).toBe(true);
    expect(path.done).toBe(false);
    expect(path.future).toBe(4);
    expect(l.steps).toBe(0);
    expect(l.tries[w.start]![path.a]).toBe(1);
  });
  it('compares hypothetical and actual targets on a frozen copy of next-state values', () => {
    for (const mode of ['q', 'sarsa'] as const) {
      const l = newLearner(room, room.start);
      for (let i = 0; i < 500; i++) {
        const ev = tryStep(room, l, room.start, mode, 0.25, 0.3);
        const pair = compareTargets(
          ev.reward,
          room.discount,
          ev.nextValues,
          ev.next < 0 ? 2 : ev.next,
          ev.done,
        );
        expect(pair[mode]).toBeCloseTo(ev.target, 12);
        expect(pair.q).toBeGreaterThanOrEqual(pair.sarsa);
        expect(outcomes(room, ev.s, ev.a).some((o) => o.dir === ev.actual && o.to === ev.to)).toBe(
          true,
        );
      }
      expect(l.tries.flat().reduce((n, v) => n + v, 0)).toBe(500);
    }
  });
  it('matches the reported two-method means to six independent training runs', () => {
    const d = pairedHistory(room, 0.2, 0.2);
    expect(d.rows).toHaveLength(6);
    for (const [i, rule] of (['q', 'sarsa'] as const).entries()) {
      const scores = d.rows.map(({ seed }) => {
        const l = newLearner(room, room.start, seed);
        learn(room, l, room.start, rule, 0.2, 0.2, 250);
        return l.returns.slice(-50).reduce((n, x) => n + x, 0) / 50;
      });
      expect(d[rule]).toBeCloseTo(scores.reduce((n, x) => n + x, 0) / 6, 12);
      expect(d.scores[i]!.slice(-5).reduce((n, x) => n + x, 0) / 5).toBeCloseTo(d[rule], 12);
    }
  });
  it('validates settings and reproduces the next random decisions on a language switch', () => {
    expect(validRewards(example)).toBe(true);
    const l = newLearner(room, room.start),
      b = newBandit(3, 3);
    for (const op of example.ops) runOp(room, l, 'q', op);
    for (const op of example.pulls) runArm(b, example.odds, op);
    const copy = replayRewards(example);
    expect(copy.l.q).toEqual(l.q);
    expect(copy.b.history).toEqual(b.history);
    expect(tryStep(room, copy.l, room.start, 'q', 0.2, 0.2)).toEqual(
      tryStep(room, l, room.start, 'q', 0.2, 0.2),
    );
    expect(pull(b, example.odds, 0.2)).toEqual(pull(copy.b, example.odds, 0.2));
    for (const patch of [
      { ops: [[1, NaN, 0.2]] },
      { world: { ...room, start: 3 } },
      { mode: 'plan' },
      { armTime: 102 },
      { pulls: [[300, 0.2]] },
      { ops: Array(11).fill([1000, 0.5, 0.5]) },
    ])
      expect(validRewards({ ...example, ...patch })).toBe(false);
  });
});
