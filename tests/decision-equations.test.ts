import { expect, it } from 'vitest';
import { renderToString } from 'katex';
import { makeMarks, layouts, nearest, principal, far } from '../src/lib/classic-ml';
import { trainBoundaries, clusterFrames } from '../src/lib/boundary-study';
import {
  logisticMath,
  nearestMath,
  treeMath,
  kernelMath,
  clusterMath,
  projectionMath,
} from '../src/lib/boundary-equations';
import {
  readLayout,
  solve,
  active,
  actionValue,
  newBandit,
  newLearner,
  pull,
  type World,
} from '../src/lib/rl-lab';
import { rooms, runOp, inspectArm } from '../src/lib/reward-study';
import { actionMath, tdMath, armMath } from '../src/lib/reward-equations';

function check(...items: ({ rule: string; value: string } | undefined)[]) {
  for (const p of items)
    if (p)
      for (const x of [p.rule, p.value]) {
        if (/NaN|undefined|Infinity/.test(x)) throw Error(x);
        renderToString(x, {
          trust: false,
          strict: 'error',
          throwOnError: true,
          maxExpand: 300,
          maxSize: 15,
        });
      }
}
it('separates votes, logistic scores, leaf proportions and signed contributions', () => {
  for (const layout of layouts) {
    const data = makeMarks(layout),
      training = data.filter((m) => !m.test);
    for (const border of ['line', 'curve'] as const) {
      const m = trainBoundaries(data, { k: 6, depth: 3, strict: 1, border })!;
      for (const loc of [
        [0, 0],
        [-1, 1],
        [0.1, 0.25],
      ] as const) {
        const { dot, chance, z } = logisticMath(m.line, loc);
        const { distance, vote } = nearestMath(nearest(training, loc, 6), loc);
        const { b, o, kernel, score } = kernelMath(m.margin.margin, loc);
        check(dot, chance, distance, vote, treeMath(m.tree.tree, loc), kernel, score);
        expect(b + o + m.margin.margin.b).toBeCloseTo(m.margin.decision(loc), 10);
        expect(1 / (1 + Math.exp(-z))).toBeCloseTo(m.line.value(loc), 12);
      }
    }
  }
});
it('ties the selected dot to the current cluster and the discarded variance', () => {
  for (const layout of layouts) {
    const data = makeMarks(layout);
    const frames = clusterFrames(data, [
      [-0.5, 0],
      [0.5, 0],
    ]);
    for (const frame of frames) {
      const calcs = data.map((_, i) => clusterMath(data, frame, i));
      if (frame.loss !== undefined)
        expect(calcs.reduce((s, q) => s + q.d2, 0)).toBeCloseTo(frame.loss, 10);
      const focus = calcs[0]!;
      check(focus.placement, focus.recenter, focus.objective);
      if (frame.phase === 'move') expect(focus.avg).toEqual(frame.centres[focus.c]);
    }
    const axes = principal(data);
    for (const t of [0, 33, 100]) {
      const points = data.map((m) => projectionMath(m, axes, t));
      check(points[0]!.explained, points[0]!.projected);
      const movement = points.reduce((s, q, i) => s + far(data[i]!, q.p) ** 2, 0);
      expect(movement).toBeCloseTo(axes.sizes[1] * (data.length - 1) * (t / 100) ** 2, 9);
    }
  }
});
it('matches all action sums on every board and uses the recorded transition to update Q', () => {
  for (const id of rooms) {
    const w: World = { ...readLayout(id), slip: 0.2, step: -1, goal: 10, pit: -10, discount: 0.9 };
    const v = solve(w)[3]!;
    w.tiles.forEach((_, s) => {
      if (!active(w, s)) return;
      const action = [0, 1, 2, 3].map((a) => actionValue(w, v, s, a));
      action.forEach((x, a) => {
        const wmath = actionMath(w, v, s, a, action);
        expect(wmath.branch.reduce((p, b) => p + b.term, 0)).toBeCloseTo(x, 12);
        if (s === w.start) check(...wmath.partial, wmath.sum, wmath.best);
      });
    });
    for (const rule of ['q', 'sarsa'] as const) {
      const l = newLearner(w, w.start);
      const terminal = new Set<boolean>();
      for (let i = 0; i < 2000; i++) {
        const rec = runOp(w, l, rule, [0, 0.2, 0.2])!;
        const future = rec.done
          ? 0
          : rule === 'q'
            ? Math.max(...rec.nextValues)
            : rec.nextValues[rec.next]!;
        expect(rec.future).toBe(future);
        expect(rec.before + 0.2 * (rec.reward + 0.9 * future - rec.before)).toBeCloseTo(
          rec.after,
          12,
        );
        if (!terminal.has(rec.done)) {
          terminal.add(rec.done);
          const result = tdMath(rule, 0.9, rec);
          check(result.error, result.target, result.value);
        }
      }
    }
  }
  const b = newBandit(3, 1);
  expect(inspectArm(b, 0)).toBeUndefined();
  for (let i = 0; i < 1000; i++) {
    const played = pull(b, [0.3, 0.5, 0.7], 0.2);
    expect(inspectArm(b, i + 1)).toEqual({ ...played, speed: 0.2 });
    if (i % 97 === 0) {
      const p = armMath({ ...played, speed: 0.2 });
      check(p.bias, ...p.prefs, p.next);
    }
    expect(played.after.reduce((s, z) => s + z, 0)).toBeCloseTo(0, 11);
  }
});
