import { it, expect } from 'vitest';
import { renderToString } from 'katex';
import { labs } from '../src/data/labs';
import { experiments } from '../src/data/experiment-guides';
import { demos } from '../src/data/demos';
import { runLab } from '../src/lib/lab-engine';
import {
  atStart,
  kernel,
  readUrl,
  labUrl,
  readFrame,
  nearest,
  splitScore,
  sweep,
} from '../src/lib/experiment-inspect';
it('has two bounded trials, a formula, four phases and a keyed prediction for every experiment', () => {
  expect(Object.keys(experiments).sort()).toEqual(labs.map((l) => l.id).sort());
  for (const lab of labs) {
    const g = experiments[lab.id]!;
    expect(demos.some((d) => d.id === g.demo)).toBe(true);
    expect(renderToString(g.formula, { throwOnError: true })).toContain('katex');
    for (const locale of ['en', 'zh'] as const) {
      const copy = g.words[locale];
      expect(copy.phases).toHaveLength(4);
      expect(copy.trialNames).toHaveLength(2);
      expect(copy.choices).toHaveLength(3);
      expect(copy.choices[g.answer]).toBeTruthy();
      for (const [a, b] of g.trials) {
        const saved = { a, b, pick: 2, stage: 1 };
        expect(readFrame(lab, saved), lab.id).toEqual(saved);
        const address = new URL(labUrl(locale, lab.id, saved), 'https://example.org');
        expect(readUrl(lab, address.search)).toEqual(saved);
      }
    }
  }
});
it('rejects invalid control settings and never loads editor input through a link', () => {
  const lab = labs.find((l) => l.id === 'sampling')!;
  const frame = atStart(lab);
  for (const key of [
    '?a=0',
    '?b=1.5',
    '?stage=7',
    '?a=abc',
    '?pick=-1',
    '?a=1e1',
    '?a=NaN',
    '?a=1.11',
  ])
    expect(readUrl(lab, key)).toBeUndefined();
  expect(readFrame(lab, { ...frame, code: 'untrusted' })).toEqual(frame);
  expect(readUrl(lab, '?code=3')).toEqual(frame);
});
it('keeps search queue order and reconstructs adjacent open squares', () => {
  for (let a = 0; a <= 10; a++)
    for (let b = 0; b <= 3; b += 0.25) {
      const r = runLab('search', a, b),
        v = r.trace!,
        path = v.solution!;
      expect(path.length - 1).toBe(r.stats[0]!.value);
      expect(
        path
          .slice(1)
          .every(
            (p, i) =>
              Math.abs(Math.floor(p / 6) - Math.floor(path[i]! / 6)) +
                Math.abs((p % 6) - (path[i]! % 6)) ===
              1,
          ),
      ).toBe(true);
      expect(path.every((p) => r.matrix!.flat()[p] === 2)).toBe(true);
      expect(
        v.frontier!.every(
          (q, i) =>
            q[0]!.cell === v.visits![i] &&
            q.every((x) => x.distance + b * x.estimate >= q[0]!.distance + b * q[0]!.estimate),
        ),
      ).toBe(true);
    }
});
it('checks each minimax root against exhaustive evaluation and counts actual leaves', () => {
  for (let a = -10; a <= 10; a++)
    for (const order of [0, 1]) {
      const r = runLab('minimax', a, order);
      expect(r.stats.map((x) => x.value)).toEqual([
        Math.max(0, Math.min(9, Math.max(a, 5))),
        r.trace!.visits!.length,
        8 - r.trace!.visits!.length,
      ]);
    }
});
it('uses real resolution parents and literals with opposite signs', () => {
  for (let a = 1; a <= 3; a++)
    for (let b = 1; b <= 8; b++) {
      const v = runLab('resolution', a, b).trace!,
        c = v.left!,
        n = c.length - v.links!.length;
      v.links!.forEach(([i, j, lit], k) => {
        expect(i).toBeLessThan(n + k);
        expect(j).toBeLessThan(n + k);
        expect(c[i]).toContain(lit);
        expect(c[j]).toContain(-lit);
        const merged = new Set([
          ...c[i]!.filter((v) => v !== lit),
          ...c[j]!.filter((v) => v !== -lit),
        ]);
        expect([...merged].sort((a, b) => a - b)).toEqual(c[n + k]);
      });
    }
});
it('keeps all legal three-variable assignments during domain pruning', () => {
  for (let a = 1; a <= 3; a++)
    for (let b = 1; b <= 3; b++) {
      const v = runLab('constraints', a, b).trace!;
      for (const y of [1, 2, 3].filter((y) => y !== a && y !== b))
        for (const d of v.domains!) {
          expect(d[0]).toContain(a);
          expect(d[1]).toContain(y);
          expect(d[2]).toContain(6 - a - y);
        }
    }
});
it('computes vote rank, both child impurities and the updated means from plotted points', () => {
  for (let a = -30; a <= 30; a++) {
    const k = runLab('knn', a / 10, 9);
    expect(
      nearest(k.points!, a / 10)
        .slice(0, 9)
        .filter((p) => p.p.group === 0),
    ).toHaveLength(Number(k.stats[1]!.value));
  }
  for (let i = 0; i <= 9; i++)
    for (let b = -1; b <= 9; b++) {
      const cut = i + 0.5,
        r = runLab('decision-tree', cut, b);
      expect(splitScore(r.points!, cut).reduce((v, z) => v + (z.g * z.n) / 10, 0)).toBeCloseTo(
        Number(r.stats[1]!.value),
        13,
      );
    }
  for (let a = 2; a <= 5; a++)
    for (let b = 1; b <= 12; b++) {
      const r = runLab('kmeans', a, b);
      for (const [j, c] of r.points!.slice(45).entries()) {
        const assigned = r.points!.slice(0, 45).filter((_, i) => r.trace!.assignment![i] === j);
        for (const d of ['x', 'y'] as const)
          expect(c[d]).toBeCloseTo(
            assigned.length
              ? assigned.reduce((s, p) => s + p[d], 0) / assigned.length
              : r.trace!.before![j]![d],
            12,
          );
      }
    }
});
it('matches every output patch, all query coordinates and the two unmasked ties', () => {
  for (let a = 0; a <= 2; a++)
    for (let b = 0; b <= 5; b += 0.5) {
      const r = runLab('convolution', a, b);
      for (let i = 0; i < 9; i++) expect(kernel(r, i).answer).toBeCloseTo(r.matrix!.flat()[i]!, 11);
    }
  for (let i = 1; i <= 20; i++)
    for (let j = 0; j < 3; j++) {
      const r = runLab('attention', i / 10, j);
      expect(r.trace!.output![j]).toEqual(r.stats.slice(1).map((v) => v.value));
      expect(r.matrix![0]![0]).toBeCloseTo(r.matrix![0]![2]!, 12);
      expect(r.matrix![1]![1]).toBeCloseTo(r.matrix![1]![2]!, 12);
    }
});
it('recounts tokens after every character-pair merge', () => {
  for (let b = 0; b <= 2; b++) {
    const t = runLab('bpe', 10, b).trace!;
    t.words!.slice(1).forEach((now, i) => {
      const before = t.words![i]!,
        p = t.pairs![i]![0]!;
      expect(before.flat().length - now.flat().length).toBe(p.count);
      expect(now.map((w) => w.join(''))).toEqual(before.map((w) => w.join('')));
    });
  }
});
it('shows empirical rewards and the last update from the start state', () => {
  for (let n = 1; n <= 20; n++) {
    const r = runLab('qlearning', 30, n / 20),
      q = r.trace!.directions!,
      u = r.trace!.qUpdate!;
    expect(q.flat().every(Number.isFinite)).toBe(true);
    expect(r.matrix!.flat()).toEqual(q.map((v) => Math.max(...v)));
    expect(u.value).toBeCloseTo(u.old + 0.3 * (u.reward + 0.95 * u.future - u.old), 13);
    expect(u.value).toBe(q[0]![u.action]);
    const z = runLab('bandits', n / 20, 500),
      pulls = z.trace!.pulls!;
    expect(pulls.reduce((s, v) => s + v.reward, 0)).toBe(z.stats[0]!.value);
    expect(z.matrix![0]).toEqual([0, 1, 2].map((i) => pulls.filter((p) => p.arm === i).length));
  }
});
it('makes the treatment table agree with the observed comparison even when its sign reverses', () => {
  for (let j = 2; j <= 18; j++)
    for (let b = -6; b <= 6; b += 0.5) {
      const a = j / 20,
        r = runLab('causal', a, b),
        mix = r.matrix!;
      expect(mix[1]![1]).toBe(a);
      expect(mix[0]![1]).toBeCloseTo(1 - a, 15);
      const arm = (t: number) => mix.reduce((s, vals, c) => s + vals[t]! * (2 * t + c * b), 0);
      expect(arm(1) - arm(0)).toBeCloseTo(Number(r.stats[0]!.value), 12);
    }
});
it('animates only legal frames and keeps manual steps precise', () => {
  for (const lab of labs) {
    const frame = atStart(lab),
      sim = sweep(lab, frame, runLab(lab.id, frame.a, frame.b));
    expect(sim.n).toBeGreaterThan(0);
    for (let j = 0; j <= sim.n; j++) {
      const step = sim.next(j);
      expect(readFrame(lab, step)).toEqual(step);
      expect(sweep(lab, step, runLab(lab.id, step.a, step.b)).at).toBe(j);
    }
  }
});
