import { describe, it, expect } from 'vitest';
import d from '../src/data/project-inputs.json';
import {
  spam,
  forecast,
  recommend,
  classify,
  generateNames,
  retrieve,
  advanceRobot,
  trainRobot,
  fruit,
  school,
  faces,
  matchStats,
  service,
  comparePrint,
  total,
} from '../src/lib/project-lab';
import report from '../projects/double-q-results.json';
import { restoreTrial } from '../src/components/projects/Experiment';

describe('project experiments', () => {
  it('counts training messages once but scores each query word and treats a tie as normal', () => {
    const ds = d['text-classification'].en;
    expect(spam('free phone', ds).product).toBe(10);
    expect(spam('free   free', ds).product).toBe(25);
    expect(spam('unknown', ds).junk).toBe(false);
    expect(spam('', ds)).toEqual({ product: 1, rows: [], junk: false });
  });
  it('keeps a single forecast origin for week five and varies the origin of the rolling backtest', () => {
    const ds = d['time-series'].en;
    expect(forecast(ds, 0).week.every((x) => x.predicted === 59)).toBe(true);
    const f = forecast(ds, 2);
    expect(f.week[0]!.predicted).toBe(37.2);
    expect(f.rolling[0]!.predicted).toBeCloseTo(25 + 29 / 7);
    const moved = forecast({ ...ds, week5: ds.week5.map((x) => x + 1000) }, 2);
    expect(f.week.map((t) => t.predicted)).toEqual(moved.week.map((t) => t.predicted));
    expect(moved.rolling).toEqual(f.rolling);
  });
  it('does not invent an estimate with no shared ratings or mutate the training set', () => {
    const ds = d.recommendation.en;
    const model = recommend(ds, 0, 5, false);
    expect(model.estimate).toBe(5);
    expect(recommend(ds, 0, 2, true).estimate).toBeNull();
    expect(ds.ratings.Mia['Moon Train']).toBe(5);
  });
  it('inverts all 35 pixels and can undo a single smudge', () => {
    const ds = d['image-classification'].en;
    expect(new Set(ds.flips).size).toBe(35);
    for (let i = 0; i < 5; i++) {
      expect(classify(ds, i, 1, [ds.flips[0]!]).distance[i]).toBe(0);
      expect(classify(ds, i, 35, []).distance[i]).toBe(35);
      expect(classify(ds, i, 0, []).best).toBe(i);
    }
  });
  it('draws from the whole conditional count, including the end symbol', () => {
    for (const ds of Object.values(d['small-language-model']))
      for (const k of [1, 2]) {
        const batch = generateNames(ds, k);
        expect(batch).toHaveLength(10);
        for (const { trace, text } of batch) {
          expect(trace[0]!.key).toBe('^'.repeat(k));
          expect(text.length).toBeLessThanOrEqual(15);
          expect(
            trace
              .map((t) => t.pick)
              .join('')
              .replace('$', ''),
          ).toBe(text);
          for (const t of trace) expect(total(t.options.map(([, n]) => n))).toBe(t.sum);
        }
      }
  });
  it('checks the cutoff only for the highest ranked note', () => {
    const ds = d.retrieval.en;
    expect(retrieve(ds, 'the', true, 1).accepted).toBe(false);
    expect(retrieve(ds, 'cactus', true, 1).first.score).toBeCloseTo(Math.log(8));
    expect(retrieve(ds, '', true, 0).accepted).toBe(true);
    expect(retrieve(ds, 'cactus', false, 1).accepted).toBe(true);
    expect(retrieve(ds, 'CACTUS', true, 1).accepted).toBe(false);
  });
  it('respects the walls, the exit and deterministic ties', () => {
    const ds = d['reinforcement-learning'].en;
    expect(advanceRobot(ds.plan, 6, 1)).toBe(6);
    expect(advanceRobot(ds.plan, 0, 2)).toBe(0);
    expect(trainRobot(ds, 0, -10).loop).toBe(true);
    expect(trainRobot(ds, 300, -10).route).toEqual([5, 6, 1, 2, 3, 8, 9]);
    expect(trainRobot(ds, 300, 0).route).toContain(7);
  });
  it('shows the 0.5 prediction at initialization and keeps test rows out of the update', () => {
    const ds = d.tabular.en;
    expect(fruit(ds, 0).chance(2, 9)).toBe(0.5);
    const fitted = fruit(ds, 200),
      other = fruit({ ...ds, test: [] }, 200);
    expect([fitted.train, fitted.test]).toEqual([18, 7]);
    expect(other.chance(8, 5)).toBe(fitted.chance(8, 5));
    expect(other.test).toBe(0);
  });
  it('uses identical simulated students to contrast effects inside the team strata', () => {
    const x = school(d.causal.en, 1, false, 0),
      y = school(d.causal.en, 1, false, 2);
    expect(x[0]!.gap).toBeCloseTo(1.74, 2);
    expect(x[1]!.gap).toBeLessThan(0);
    x.forEach((row, i) => expect(y[i]!.gap! - row.gap!).toBeCloseTo(2, 12));
  });
  it('selects each conditional row from faces compatible with the previous one', () => {
    const ds = d.generative.zh;
    for (let i = 0; i < 12; i++) {
      const f = faces(ds, i);
      expect(f.eligible[0]).toHaveLength(8);
      f.eligible.forEach((choices, k) => {
        expect(choices.some((j) => ds.faces[j]![k] === f.conditional[k])).toBe(true);
        if (k)
          expect(choices.every((j) => ds.faces[j]![k - 1] === f.conditional[k - 1])).toBe(true);
      });
    }
  });
  it('counts both tails of the exact conditional score distribution, even a tie', () => {
    const ds = d.reproduction.en;
    expect(matchStats(ds, 0).tail).toBeCloseTo(0.7475, 4);
    expect(matchStats(ds, 5).tail).toBeCloseTo(1, 12);
    for (let i = 0; i < ds.scores.length; i++) {
      const { distribution } = matchStats(ds, i);
      expect(total(distribution.map((t) => t.p))).toBeCloseTo(1, 12);
      expect(distribution.every((t) => t.p >= 0)).toBe(true);
    }
  });
  it('identifies each validation boundary, including Python Boolean handling', () => {
    const bad = '{"soft":true,"smell":7}';
    expect(service(bad, false, false)).toMatchObject({ ok: true, label: 'not ripe' });
    expect(service(bad, true, true)).toMatchObject({ ok: false, step: 2 });
    for (const [s, i] of [
      ['?', 0],
      ['[]', 1],
      ['{"soft":1}', 1],
      ['{"soft":8,"smell":-1}', 2],
      ['{"soft":8,"smell":1e1000}', 2],
    ] as const)
      expect(service(s, true, false)).toMatchObject({ ok: false, step: i });
    expect(service('{"soft":5,"smell":4.99}', true, false)).toMatchObject({
      ok: true,
      p: 0.5,
      label: 'ripe',
    });
  });
  it('distinguishes missing, extra and different lines even on CRLF', () => {
    expect(comparePrint('x\r\ny\r\n', 'x\ny')).toEqual({ match: true, count: 2 });
    expect(comparePrint('x\ny', 'x\nz')).toEqual({
      match: false,
      line: 2,
      actual: 'y',
      expected: 'z',
    });
    expect(comparePrint('x', 'x\ny')).toMatchObject({ match: false, line: 2, actual: undefined });
    expect(comparePrint('x\ny', 'x')).toMatchObject({ match: false, line: 2, expected: undefined });
  });
  it('rejects invalid handoffs and keeps the default corpus in the new language', () => {
    expect(
      restoreTrial('image-classification', false, { a: 5, b: 36, pixels: [35] }),
    ).toMatchObject({ a: 3, b: 6, pixels: [] });
    expect(
      restoreTrial('image-classification', false, { a: 0, b: 35, pixels: [0, 2, 2] }),
    ).toMatchObject({ a: 0, b: 35, pixels: [0, 2] });
    expect(restoreTrial('causal', true, { a: 40, b: 1, c: 1.9 })).toMatchObject({
      a: 1,
      b: 1,
      c: 0,
    });
    expect(restoreTrial('text-classification', true, { text: 'free' }).text).toBe('免费 手机');
    expect(restoreTrial('text-classification', true, { text: 'free', edited: true }).text).toBe(
      'free',
    );
  });
  it('preserves the measured endpoints and standard errors of all four paper replications', () => {
    expect(report.arms).toHaveLength(4);
    const slow = report.arms.filter((a) => a.power === 0.8);
    expect(slow[0]!.rows.at(-1)![1]).toBeCloseTo(-0.9157, 4);
    expect(slow[1]!.rows.at(-1)![1]).toBeCloseTo(0.1564, 4);
    for (const a of report.arms) {
      expect(a.rows).toHaveLength(100);
      a.rows.forEach((r, i) => {
        expect(r[0]).toBe((i + 1) * 100);
        expect(r.every(Number.isFinite)).toBe(true);
        expect(r[2]).toBeGreaterThan(0);
        expect(r[4]).toBeGreaterThanOrEqual(0);
      });
    }
  });
});
