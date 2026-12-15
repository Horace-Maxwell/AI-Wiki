import { describe, expect, it } from 'vitest';
import reference from './fixtures/classic-ml.json';
import {
  closest,
  fitLine,
  fitMargin,
  growTree,
  layouts,
  makeMarks,
  marginAt,
  nearest,
  principal,
  recentre,
  score,
  spread,
  walk,
  type Likeness,
  type Mark,
  type Spot,
} from '../src/lib/classic-ml';

describe('classical methods match scikit-learn', () => {
  const grid = reference.grid as unknown as Spot[];
  reference.cases.forEach((c, n) => {
    const marks = c.points.map(([x, y], i): Mark => ({
      x: x!,
      y: y!,
      side: c.sides[i] as 0 | 1,
      test: false,
    }));
    it(`case ${n}: logistic regression`, () => {
      const { w, b } = fitLine(marks);
      [...w, b].forEach((v, i) => expect(v).toBeCloseTo(c.line[i]!, 5));
    });
    it(`case ${n}: nearest neighbours and tree`, () => {
      const tree = growTree(marks, 3);
      grid.forEach((at, i) => {
        expect(nearest(marks, at, 5).filter((m) => m.side).length / 5).toBeCloseTo(c.nearest[i]!);
        const leaf = walk(tree, at).at(-1)!;
        expect(leaf.blue / leaf.count).toBeCloseTo(c.tree[i]!, 8);
      });
    });
    it(`case ${n}: support vector machines`, () => {
      for (const [key, values] of Object.entries(c.margin)) {
        const [kind, C] = key.split('-');
        const m = fitMargin(marks, kind as Likeness, Number(C));
        grid.forEach((at, i) => expect(marginAt(m, at), key).toBeCloseTo(values[i]!, 3));
      }
    });
    it(`case ${n}: k-means and principal directions`, () => {
      let centres = marks.slice(0, 3).map((m): Spot => [m.x, m.y]);
      let group: number[] = [];
      for (let i = 0; i < 100; i++) {
        group = marks.map((m) => closest(centres, m));
        centres = recentre(marks, centres, group);
      }
      centres.forEach((p, k) => p.forEach((v, i) => expect(v).toBeCloseTo(c.centres[k]![i]!, 8)));
      expect(spread(marks, centres, group)).toBeCloseTo(c.spread, 8);
      const p = principal(marks);
      p.sizes.forEach((v, i) => expect(v).toBeCloseTo(c.sizes[i]!, 8));
      expect(Math.abs(p.way[0] * c.way[0]! + p.way[1] * c.way[1]!)).toBeCloseTo(1, 8);
    });
  });
});

it('sample layouts behave as the page says', () => {
  const rows = layouts.map((layout) => {
    const marks = makeMarks(layout);
    const train = marks.filter((m) => !m.test);
    const test = marks.filter((m) => m.test);
    const { w, b } = fitLine(train);
    const curve = fitMargin(train, 'curve', 1);
    const rate = (guess: (at: Spot) => 0 | 1) => [
      score(train, guess).right / train.length,
      score(test, guess).right / test.length,
    ];
    const tree = (depth: number) => {
      const t = growTree(train, depth);
      return rate((at) => {
        const leaf = walk(t, at).at(-1)!;
        return leaf.blue * 2 > leaf.count ? 1 : 0;
      });
    };
    const near = (k: number) =>
      rate((at) => (nearest(train, at, k).filter((m) => m.side).length * 2 > k ? 1 : 0));
    return {
      layout,
      line: rate(([x, y]) => (w[0] * x + w[1] * y + b > 0 ? 1 : 0)),
      curve: rate((at) => (marginAt(curve, at) > 0 ? 1 : 0)),
      near1: near(1),
      near15: near(15),
      tree2: tree(2),
      tree8: tree(8),
    };
  });
  const of = (name: string) => rows.find((r) => r.layout === name)!;
  // A straight line cannot handle a ring or opposite corners; a curved margin can.
  for (const name of ['ring', 'corners']) {
    expect(of(name).line[1]).toBeLessThan(0.75);
    expect(of(name).curve[1]).toBeGreaterThan(0.85);
  }
  // Memorising noisy groups: perfect on training dots, worse on held-back ones.
  expect(of('groups').near1[0]).toBe(1);
  expect(of('groups').near1[1]).toBeLessThan(of('groups').near15[1]!);
});
