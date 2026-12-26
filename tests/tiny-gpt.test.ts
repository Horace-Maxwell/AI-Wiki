import { describe, it, expect } from 'vitest';
import { advance, start } from '../src/components/studio/train-state';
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
