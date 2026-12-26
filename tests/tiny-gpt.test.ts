import { describe, it, expect } from 'vitest';
import {
  advance,
  start,
  hardestGuess,
  captureWeights,
  previewAt,
  promptFor,
} from '../src/components/studio/train-state';
import {
  choose,
  corpora,
  createModel,
  distribution,
  forward,
  meanLoss,
  parameters,
  probe,
  promptTokens,
  readData,
  trainOne,
  type Parameter,
} from '../src/lib/tiny-gpt';

describe('tiny GPT training desk', () => {
  it('plays back exact predictions without rolling back live parameters or Adam state', () => {
    for (const source of corpora) {
      const run = start(source);
      const saved = run.model.weights.token.x.slice();
      const schedule = [0.003, 0.03, 0.03, 0.1, 0.003, 0.01, 0.01, 0.03];
      const ids = promptTokens(run.data, promptFor(run.data))!;
      const predictions = [Array.from(forward(run.model, ids).probabilities.at(-1)!)];
      for (const rate of schedule) {
        advance(run, rate);
        predictions.push(Array.from(forward(run.model, ids).probabilities.at(-1)!));
      }
      const final = captureWeights(run.model);
      const m = run.model.weights.token.m.slice(),
        v = run.model.weights.token.v.slice();
      for (let i = schedule.length; i >= 0; i--) {
        const net = previewAt(run, i);
        expect(net.steps).toBe(i);
        expect(meanLoss(net, run.data.test)).toBeCloseTo(run.history[i]!.test, 11);
        expect(Array.from(forward(net, ids).probabilities.at(-1)!)).toEqual(predictions[i]);
        const hard = hardestGuess(net, run.data);
        const line = run.data.test[hard.index]!;
        expect(line[hard.pos + 1]).toEqual(hard.target);
        expect(-Math.log(hard.prob)).toBeCloseTo(hard.loss, 10);
        expect(hard.loss).toBeGreaterThanOrEqual(run.history[i]!.test);
      }
      expect(previewAt(run, 0).weights.token.x).toEqual(saved);
      expect(captureWeights(run.model)).toEqual(final);
      expect(run.model.weights.token.m).toEqual(m);
      expect(run.model.weights.token.v).toEqual(v);
      for (const i of [NaN, -1, 0.25, schedule.length + 1])
        expect(() => previewAt(run, i)).toThrow(RangeError);
    }
  });
  it('matches the independent NumPy program at several checkpoints, including the validation reversal', () => {
    const run = start(corpora[0]!);
    expect(parameters(run.model)).toBe(744);
    for (let i = 0; i < 40; i++) advance(run, 0.03);
    for (const [step, train, test] of [
      [0, 2.400623, 2.393275],
      [10, 0.810268, 0.984615],
      [20, 0.487597, 0.748339],
      [30, 0.404381, 0.845209],
      [40, 0.381434, 0.962581],
    ] as const) {
      expect(run.history[step]!.train).toBeCloseTo(train, 5);
      expect(run.history[step]!.test).toBeCloseTo(test, 5);
    }
    const ids = promptTokens(run.data, 'red ball rolls')!;
    expect(forward(run.model, ids).probabilities.at(-1)![4]).toBeCloseTo(0.962591, 5);
    expect(
      forward(run.model, promptTokens(run.data, 'blue ball rolls')!).probabilities.at(-1)![6],
    ).toBeGreaterThan(0.96);
  });

  it('does not read future tokens even when their embeddings differ', () => {
    const { model } = start(corpora[0]!);
    const a = forward(model, [0, 1, 2, 3, 4]),
      b = forward(model, [0, 1, 2, 5, 6]);
    expect(a.probabilities.slice(0, 3)).toEqual(b.probabilities.slice(0, 3));
    for (const head of a.heads)
      head.forEach(({ prob }, i) => {
        expect(prob).toHaveLength(i + 1);
        expect(prob.reduce((x, y) => x + y, 0)).toBeCloseTo(1, 13);
      });
  });
  it('checks every scalar gradient against central differences on sentences of different lengths', () => {
    const { model, data } = start({ train: 'a b a\nb a\nc c a a', test: 'a b' });
    meanLoss(model, data.train, true);
    let worst = 0;
    const eps = 1e-5;
    for (const w of Object.values(model.weights))
      for (let i = 0; i < w.x.length; i++) {
        const x = w.x[i]!;
        w.x[i] = x + eps;
        const hi = meanLoss(model, data.train);
        w.x[i] = x - eps;
        const lo = meanLoss(model, data.train);
        w.x[i] = x;
        worst = Math.max(worst, Math.abs(w.g[i]! - (hi - lo) / (2 * eps)));
      }
    expect(worst).toBeLessThan(1e-7);
  });
  it('predicts the next Adam update without changing weights or moments', () => {
    const { model, data } = start(corpora[1]!);
    for (let i = 0; i < 10; i++) trainOne(model, data.train, 0.01);
    const before = structuredClone(model);
    const keys = Object.keys(model.weights) as Parameter[];
    const predictions = keys.map((k) => probe(model, data.train, k, 4, 0.03));
    for (const k of keys) {
      expect(model.weights[k].x).toEqual(before.weights[k].x);
      expect(model.weights[k].m).toEqual(before.weights[k].m);
    }
    trainOne(model, data.train, 0.03);
    keys.forEach((k, i) => expect(model.weights[k].x[4]).toEqual(predictions[i]!.next));
  });
  it('only the training set affects updates; held-out loss may change', () => {
    const a = start(corpora[0]!),
      b = start({ ...corpora[0]!, test: 'red rolls rolls' });
    for (let i = 0; i < 3; i++) {
      advance(a, 0.03);
      advance(b, 0.03);
    }
    expect(a.model).toEqual(b.model);
    expect(a.history.at(-1)!.test).not.toBe(b.history.at(-1)!.test);
  });
  it('rejects leakage, unrepresentable data, unsafe indices and excessive context', () => {
    const example = { train: 'x y\ny x', test: 'y y' };
    expect(readData({ ...example, test: 'x   y' })).toBe('leak');
    expect(readData({ ...example, test: 'a x' })).toBe('unknown');
    expect(readData({ ...example, test: 'x' })).toBe('length');
    expect(readData({ ...example, train: '↵ x\nx y' })).toBe('word');
    const data = start(example).data;
    expect(promptTokens(data, 'new')).toBeNull();
    expect(promptTokens(data, 'x '.repeat(9))).toBeNull();
    expect(() => forward(createModel(3), [4])).toThrow();
    expect(() => forward(createModel(3), [])).toThrow();
    expect(() => trainOne(createModel(3), data.train, NaN)).toThrow();
  });
  it('keeps greedy ties deterministic and samples a normalized distribution', () => {
    expect(Array.from(distribution([2, 2, 1], 0))).toEqual([1, 0, 0]);
    expect(Array.from(distribution([1002, 1002]))).toEqual([0.5, 0.5]);
    expect(choose([0, 0.2, 0.8], 0.15)).toBe(1);
    expect(choose([0, 0.2, 0.8], 0.21)).toBe(2);
  });
});

import { outputCredit, countPairs, tokenIntervals } from '../src/lib/training-examples';
describe('from an example to a gradient and a random draw', () => {
  it('every output contribution agrees with the tape for the full batch', () => {
    for (const source of [corpora[0]!, { train: 'x y\nz x y x\nz x', test: 'x y x\nz x x x' }]) {
      const run = start(source);
      for (const rate of [0, 0.03, 0.01]) {
        if (rate) advance(run, rate);
        const { model, data } = run;
        meanLoss(model, data.train, true);
        for (const [i, g] of model.weights.output.g.entries()) {
          const { n, rows, mean } = outputCredit(model, data, i);
          expect(mean).toBeCloseTo(g, 12);
          expect(rows).toHaveLength(n);
          expect(rows.reduce((a, b) => a + b.value, 0)).toBeCloseTo(g, 12);
        }
        expect(() => outputCredit(model, data, -1)).toThrow(RangeError);
        expect(() => outputCredit(model, data, model.weights.output.x.length)).toThrow(RangeError);
      }
    }
  });
  it('keeps whole sentences separate from endpoint counts', () => {
    const { data } = start(corpora[0]!);
    const red = data.vocab.indexOf('red');
    expect(countPairs(data, red, data.vocab.indexOf('away'))).toEqual({ train: 3, held: 1 });
    expect(countPairs(data, red, data.vocab.indexOf('back'))).toEqual({ train: 0, held: 0 });
  });
  it('the draw has the displayed endpoint convention, including zero probability', () => {
    for (const p of [
      new Float64Array([0, 0.25, 0.5, 0.25]),
      distribution([1, 2, 3], 0.7),
      distribution([0.3, 0.1], 0),
    ]) {
      const bins = tokenIntervals(p);
      expect(bins.at(-1)!.end).toBeCloseTo(1, 12);
      for (const b of bins) if (b.p > 0) expect(choose(p, (b.start + b.end) / 2)).toBe(b.id);
    }
    expect(choose([0, 0.25, 0.5, 0.25], 0)).toBe(1);
    expect(choose([0, 0.25, 0.5, 0.25], 0.25)).toBe(2);
    expect(choose([0, 0.25, 0.5, 0.25], 0.75)).toBe(3);
  });
});

import { targetAt } from '../src/components/studio/training-lens';
describe('Selected next token in the full training batch', () => {
  it('maps all token pairs including the stop marker and uneven lines to the correct contribution', () => {
    for (const corpus of [
      ...corpora,
      { train: 'blue cat\nred dog runs\nred cat runs fast now', test: 'blue dog runs' },
    ]) {
      const { data, model } = start(corpus);
      const all = [...data.train, ...data.test];
      let offset = 0;
      for (const [line, sentence] of all.entries()) {
        for (let pos = 0; pos < sentence.length - 1; pos++) {
          const selected = targetAt(data, line, pos);
          expect(selected.target).toBe(sentence[pos + 1]);
          if (line >= data.train.length) {
            expect(selected.offset).toBeNull();
            continue;
          }
          expect(selected.offset).toBe(offset);
          const { rows, n } = outputCredit(model, data, selected.target);
          const one = rows[offset++]!;
          expect(one).toMatchObject({ line, pos, target: selected.target, y: 1 });
          const h = forward(model, sentence.slice(0, pos + 1)).states.x[pos * 8]!;
          expect(one.value).toBeCloseTo((h * (one.p - 1)) / n, 12);
        }
      }
      expect(offset).toBe(data.train.reduce((sum, row) => sum + row.length - 1, 0));
      for (const [l, p] of [
        [0, -1],
        [2, 0.5],
        [0, all[0]!.length - 1],
        [all.length, 0],
        [-1, 2],
      ])
        expect(() => targetAt(data, l!, p!)).toThrow(RangeError);
    }
  });
});
