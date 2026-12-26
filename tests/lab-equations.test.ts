import { it, expect } from 'vitest';
import { renderToString } from 'katex';
import { labs } from '../src/data/labs';
import { labEquations } from '../src/lib/lab-equations';
import { runLab, softmax } from '../src/lib/lab-engine';
import { atStart, readUrl, sweep } from '../src/lib/experiment-inspect';
import { number as f, probability as p } from '../src/lib/worked';

it('covers each parameter pair and renders the corner cases and the full range of the inspector', () => {
  const rendered = new Set<string>();
  let grid = 0,
    swept = 0;
  const check = (id: string, lines: ReturnType<typeof labEquations>, strict: boolean) => {
    for (const item of lines)
      for (const tex of [item.rule, item.value]) {
        if (!tex || /undefined|Infinity|NaN/.test(tex)) throw Error(id + ' ' + tex);
        if (strict && !rendered.has(tex)) {
          renderToString(tex, {
            strict: 'error',
            throwOnError: true,
            trust: false,
            maxExpand: 300,
          });
          rendered.add(tex);
        }
      }
  };
  for (const lab of labs) {
    const frame = atStart(lab),
      id = lab.id;
    const span = (axis: typeof lab.a) =>
      Array.from({ length: 1 + Math.round((axis.max - axis.min) / axis.step) }, (_, k) =>
        Number((axis.min + k * axis.step).toFixed(6)),
      );
    const as = span(lab.a),
      bs = span(lab.b);
    for (const a of as)
      for (const b of bs) {
        const corner = [lab.a.min, lab.a.max].includes(a) && [lab.b.min, lab.b.max].includes(b);
        const r = runLab(id, a, b);
        const math = labEquations(id, { ...frame, a, b }, r);
        check(id, math, corner);
        if (corner) check(id, labEquations(id, { ...frame, a, b, pick: 500, stage: 0 }, r), true);
        grid++;
      }
    const seq = sweep(lab, frame, runLab(id, frame.a, frame.b));
    for (let j = 0; j <= seq.n; j++) {
      const next = seq.next(j);
      check(id, labEquations(id, next, runLab(id, next.a, next.b)), true);
      swept++;
    }
  }
  console.log({ grid, swept, rendered: rendered.size });
  expect(grid).toEqual(51349);
}, 45000);
it('maps a near-integer shared slider to the actual selected row', () => {
  const lab = labs.find((l) => l.id === 'attention')!;
  const a = readUrl(lab, '?b=1.0000000001');
  expect(a?.b).toEqual(1);
  expect(readUrl(lab, '?b=1.1')).toBeUndefined();
});
it('preserves the difference between centroid contributors and post-move membership', () => {
  let changed = false;
  for (let a = 2; a <= 5; a++)
    for (let b = 1; b <= 12; b++) {
      const r = runLab('kmeans', a, b);
      for (let i = 0; i < a; i++) {
        const group = r.points!.slice(0, -a).filter((_, j) => r.trace!.assignment![j] === i);
        const count = r.points!.slice(0, -a).filter((q) => q.group === i).length;
        if (group.length !== count) changed = true;
        const [sum, centre] = labEquations('kmeans', { a, b, pick: i, stage: 3 }, r);
        if (group.length) {
          expect(sum!.value).toContain('N&=' + group.length);
          expect(centre!.value).toContain(f(group.reduce((x, q) => x + q.x, 0) / group.length));
        }
        expect(centre!.value).toContain("N'_{" + i + '}&=' + count);
      }
    }
  expect(changed).toBe(true);
});
it('sums the selected arm history, reconstructs the posterior from a mixture and handles empty retrieval', () => {
  const pulls = runLab('bandits', 0.3, 500);
  for (const [i, row] of pulls.trace!.pulls!.entries()) {
    const history = pulls.trace!.pulls!.slice(0, i + 1).filter((p) => p.arm === row.arm);
    const avg = history.reduce((x, r) => x + r.reward, 0) / history.length;
    expect(avg).toBeCloseTo(row.estimate, 12);
    const [mean] = labEquations('bandits', { a: 0.3, b: 500, stage: 3, pick: i }, pulls);
    expect(mean!.value).toContain('n&=' + history.length);
  }
  for (const a of [0.05, 0.5, 1]) {
    const r = runLab('diffusion', a, 7);
    for (let i = 0; i < 90; i++) {
      const observed = r.points![i]!,
        estimate = r.points![i + 90]!;
      const V = 1 - 0.8 * a,
        root = Math.sqrt(a);
      const weights = softmax([-2, 2].map((mu) => -((observed.x - root * mu) ** 2) / (2 * V)));
      const average = weights.reduce(
        (s, w, j) => s + w * ((j ? 2 : -2) + (root * 0.2 * (observed.x - root * (j ? 2 : -2))) / V),
        0,
      );
      expect(average).toBeCloseTo(estimate.x, 11);
      expect(estimate.y).toBeCloseTo((root * 0.2 * observed.y) / V, 11);
    }
  }
  const none = labEquations(
    'retrieval',
    { a: 1, b: 10, pick: 0, stage: 3 },
    runLab('retrieval', 1, 10),
  );
  expect(none[1]!.rule).toContain('demo');
  expect(none[1]!.value).not.toContain('NaN');
});
it('checks every visible weight and column for three attention rows and all temperatures', () => {
  for (let k = 1; k <= 20; k++)
    for (let b = 0; b <= 2; b++)
      for (let i = 0; i < 3; i++) {
        const a = k / 10,
          r = runLab('attention', a, b),
          w = r.matrix![b]![i]!;
        const output = labEquations('attention', { a, b, pick: i, stage: 3 }, r);
        expect(output[1]!.value).toContain(p(w));
        expect(r.trace!.output![b]![0]).toBeCloseTo(1 - r.matrix![b]![1]!, 12);
      }
});
