import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { MiniTransformer, softmax } from '../src/lib/mini-transformer';
import { examples, inspectSentence, targetLoss, updatesAt } from '../src/lib/score-tokens';
import { texProbability, texRounded } from '../src/components/lesson/Formula';
import { lossLog, pairCounts, mergePair, followers, attend } from '../src/lib/lesson-llm';
import { traceBlock, maskedRow } from '../src/lib/block-trace';
import { topShares, selectInterval, intervals } from '../src/lib/sampling-strip';
import record from '../public/models/mini/evaluation.json';

const meta = readFileSync('public/models/mini/model.json');
const data = readFileSync('public/models/mini/weights.bin');
const manifest = JSON.parse(meta.toString('utf8'));
const model = new MiniTransformer(
  manifest,
  data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength) as ArrayBuffer,
);
const digest = (b: Buffer) => createHash('sha256').update(b).digest('hex');

describe('Scoring a real sentence', () => {
  it('keeps all positions on the supplied history, including after mistakes', () => {
    for (const text of examples) {
      const test = inspectSentence(model, text);
      if (test.issue !== null) throw Error(test.issue);
      const { rows, ids, summary } = test;
      rows.forEach((row, i) => {
        const logits = model.run(ids.slice(0, i + 1)).logits;
        const probs = softmax(logits);
        expect(row.target).toBe(ids[i + 1]);
        expect(row.probability).toBeCloseTo(probs[row.target]!, 6);
        expect(row.best).toBe(probs.indexOf(Math.max(...probs)));
        expect(row.loss).toBeCloseTo(-Math.log(row.probability), 11);
        expect(row.rank).toBe(1 + Array.from(logits).filter((n) => n > logits[row.target]!).length);
      });
      expect(summary.geometric).toBeCloseTo(
        rows.reduce((prod, row) => prod * row.probability, 1) ** (1 / rows.length),
        10,
      );
      expect(summary.perplexity * summary.geometric).toBeCloseTo(1, 10);
    }
  });
  it('has two hits of different costs in the walk-through', () => {
    const r = inspectSentence(model, examples[0]!);
    if (r.issue !== null) throw Error(r.issue);
    expect(r.ids).toEqual([27, 1739, 1127, 553, 45, 378, 498]);
    expect(r.rows[1]!.probability).toBeCloseTo(0.263598405, 7);
    expect(r.rows[1]!.gradient).toBeCloseTo(-0.736401595, 7);
    expect(r.rows[3]!.probability).toBeCloseTo(0.708135892, 7);
    expect(r.summary.correct).toBe(2);
    expect(r.summary.mean).toBeCloseTo(4.240725, 6);
    expect(r.summary.best).toBe(3);
    expect(r.summary.worst).toBe(0);
    expect(r.summary.geometric).toBeCloseTo(0.01439715, 7);
  });
  it('agrees with finite differences for every logit and the batch average', () => {
    const z = [-2, 0.04, 3.5, 1.1],
      y = 2,
      h = 1e-5;
    for (let i = 0; i < 4; i++) {
      const cost = (eps: number) =>
        targetLoss(
          z.map((v, j) => (j === i ? v + eps : v)),
          y,
        ).loss;
      const derivative = (cost(h) - cost(-h)) / (2 * h);
      expect(derivative).toBeCloseTo(softmax(z)[i]! - +(i === y), 9);
      expect(derivative / 3072).toBeCloseTo((cost(h) / 3072 - cost(-h) / 3072) / (2 * h), 10);
      if (i === y) expect(targetLoss(z, y).gradient).toBeCloseTo(derivative, 9);
    }
    expect(targetLoss([1, 1], 1)).toMatchObject({ best: 0, rank: 2 });
    expect(targetLoss([-1000, 1000], 0).loss).toBe(2000);
    expect(() => targetLoss(z, 4)).toThrow(RangeError);
    expect(() => targetLoss(z, 1.2)).toThrow(RangeError);
  });
  it('normalizes whitespace and guards empty, unsupported and long sentences', () => {
    for (const text of ['', '   ', 'A']) expect(inspectSentence(model, text).issue).toBe('short');
    expect(inspectSentence(model, 'A   NEURAL   NETWORK   ')).toEqual(
      inspectSentence(model, 'a neural network'),
    );
    expect(inspectSentence(model, 'a 未知')).toEqual({ issue: 'unknown' });
    expect(inspectSentence(model, 'a '.repeat(50))).toEqual({ issue: 'long', size: 50 });
    const max = inspectSentence(model, 'a '.repeat(49));
    expect(max.issue === null && max.rows.length).toBe(48);
  });
  it('matches the export, replay configuration and retained validation results', () => {
    const r = record.remeasured;
    expect(digest(data)).toBe(record.weights_sha256);
    expect(digest(meta)).toBe(record.manifest_sha256);
    expect(digest(readFileSync('scripts/interactive/train_mini.py'))).toBe(
      record.training_script_sha256,
    );
    expect(record.tokenizer_refit).toBe(true);
    expect(data.length).toBe(record.parameters * 2);
    expect(record.parameters).toBe(2048 * 96 + 48 * 96 + 3 * (37248 + 74208 + 384) + 192);
    expect(record.train_tokens).toBe(manifest.trainTokens);
    expect(record.training_steps).toBe(manifest.steps);
    expect(r.nats).toBeCloseTo(lossLog.at(-1)!, 3);
    expect(r.top1_count).toBe(36591);
    expect(r.top1_count / r.positions).toBeCloseTo(0.2977783203, 8);
    expect(r.positions).toBe(40 * 64 * 48);
    expect(r.windows - r.unique_starts).toBe(29);
    expect(r.perplexity).toBeCloseTo(46.59, 2);
    expect(r.geometric_p).toBeCloseTo(Math.exp(-r.nats), 10);
    expect([0, 1, 5, 13, 14].map((i) => updatesAt(i, lossLog.length))).toEqual([
      1, 1001, 5001, 13001, 14000,
    ]);
  });
});
describe('Language model equations', () => {
  it('keeps tiny and near-one probabilities distinguishable without false zeros', () => {
    expect(texProbability(0.00001)).toBe(String.raw`1\times10^{-5}`);
    expect(texProbability(0.999999)).toBe(String.raw`1-1\times10^{-6}`);
    expect(texRounded(-0.00002, 3, true)).toBe(String.raw`(-2\times10^{-5})`);
    expect(() => texProbability(-0.001)).toThrow();
    expect(() => texProbability(1.2)).toThrow();
  });
  it('checks leading spaces, repeated pairs, missing final rows and all named neighbours', () => {
    expect(model.encode(' strawberry')).toEqual([290, 279, 49, 28, 566, 51]);
    expect(model.encode('strawberry')[0]).toBe(274);
    expect(model.encode('learning two strawberry tokenization')).toHaveLength(12);
    const triple = [['a', 'a', 'a']];
    expect(pairCounts(triple)).toEqual([['a a', 2]]);
    expect(mergePair(triple, 'a a')).toEqual([['aa', 'a']]);
    const tbl = followers('the cat sat on the mat the cat ran');
    expect(tbl.has('ran')).toBe(false);
    expect([...tbl.get('cat')!]).toEqual([
      ['sat', 1],
      ['ran', 1],
    ]);
    expect(selectInterval(intervals([2, 1]), 2 / 3)).toBe(1);
    for (const [a, b, c] of [
      ['two', 'three', 0.89],
      ['two', 'four', 0.8],
      ['two', 'five', 0.75],
      ['can', 'may', 0.85],
      ['can', 'must', 0.78],
      ['before', 'after', 0.71],
      ['smaller', 'larger', 0.8],
    ] as const) {
      const pair = model.neighbours(' ' + a, 5).find((n) => model.token(n.id) === ' ' + b);
      expect(pair?.close).toBeCloseTo(c, 2);
    }
  });
  it('checks the two reading paths, scaling, masking and both residual additions', () => {
    const cat = attend(1),
      b = 1 / (1 + Math.exp(-Math.SQRT2));
    expect(cat.scores).toEqual([3, 5]);
    expect(cat.weights[1]).toBeCloseTo(b, 12);
    expect(cat.out[1]).toBeCloseTo(3 * b, 13);
    expect(cat.out[1]!.toFixed(3)).toBe('2.413');
    expect((3 * Number(b.toFixed(3))).toFixed(3)).toBe('2.412');
    const p = maskedRow([2, 1, 1, 0], 1, false).weights;
    expect(p[0]! + p[1]!).toBeCloseTo(0.731, 3);
    for (let i = -3; i <= 7; i++)
      expect(maskedRow([2, 1, i, 0], 1, true).weights).toEqual(
        maskedRow([2, 1, 7, 0], 1, true).weights,
      );
    const t = traceBlock(true);
    expect(t.stages.map((stage) => +stage[1]![0]!.toFixed(4))).toEqual([
      0, -0.3807, -0.3807, 0.7408, 0.3602,
    ]);
    expect(t.probs[1]!.map((p) => +p.toFixed(4))).toEqual([0.3957, 0.6043, 0]);
  });
  it('fixed pointer moves from second choice to first on either intervention', () => {
    const check = (heat: number, k: number) =>
      selectInterval(intervals(topShares(Array.from(softmax([2, 1, 0], heat)), k)), 0.72);
    expect([check(1, 3), check(0.5, 3), check(1, 2)]).toEqual([1, 0, 0]);
  });
});
