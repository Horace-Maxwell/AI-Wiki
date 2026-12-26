import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { MiniTransformer } from '../src/lib/mini-transformer';
import { attend, qkv, mix } from '../src/lib/lesson-llm';
import { ffFactors, traceBlock, maskedRow } from '../src/lib/block-trace';
import arrays from '../src/data/block-fixture.json';

describe('moving from tiny rows to real model weights', () => {
  it('traces both queries and preserves weights across V-only edits', () => {
    expect(attend(0).weights).toEqual([0.5, 0.5]);
    const cat = attend(1);
    expect(cat.scores).toEqual([3, 5]);
    expect(cat.out.map((n) => Number(n.toFixed(3)))).toEqual([1.196, 2.413]);
    expect(attend(1, qkv, false).weights[1]).toBeCloseTo(0.881, 3);
    const edited = attend(1, {
      ...qkv,
      Wv: [
        [2, 0],
        [-1, 0],
      ],
    });
    expect(edited.weights).toEqual(cat.weights);
    expect(edited.out[1]).toBe(0);
    expect(edited.out[0]).toBe(cat.out[0]);
    expect(mix(cat.weights, cat.v)).toEqual(cat.out);
  });
  it('applies the mask before softmax and keeps self visible', () => {
    for (let s = -3; s <= 7; s++) {
      const row = maskedRow([2, 1, s, 0], 1, true);
      expect(row.visible).toEqual([2, 1, -Infinity, -Infinity]);
      expect(row.weights.slice(2)).toEqual([0, 0]);
      expect(row.weights[0]).toBeCloseTo(0.731, 3);
      expect(row.weights[1]).toBeCloseTo(0.269, 3);
    }
    expect(maskedRow([1, 1, 1, 7], 2, false).weights[3]).toBeGreaterThan(0.98);
    expect(maskedRow([1, 1, 1, 7], 0, true).weights).toEqual([1, 0, 0, 0]);
  });
  it('matches every stage, projection and hidden entry from the NumPy cell', () => {
    const t = traceBlock(true);
    let checked = 0;
    for (const key of [
      'x',
      'h',
      'q',
      'k',
      'v',
      'probs',
      'attn',
      'a',
      'mid',
      'ff',
      'out',
    ] as const) {
      const actual = t[key].flat();
      expect(actual).toHaveLength(arrays[key].flat().length);
      arrays[key].flat().forEach((v, i) => {
        expect(actual[i]).toBeCloseTo(v, 11);
        checked++;
      });
    }
    expect(checked).toBe(141);
  });
  for (const python of [false, true])
    it(
      'separates the residuals and forbids future leakage · ' + (python ? 'seed 0' : 'hand'),
      () => {
        const block = traceBlock(python);
        expect(block.stages).toHaveLength(5);
        const changed = traceBlock(python, [block.x[0]!, block.x[1]!, [9, 8, 7, 6]]);
        expect(changed.out.slice(0, 2)).toEqual(block.out.slice(0, 2));
        expect(changed.out[2]).not.toEqual(block.out[2]);
        for (let r = 0; r < 3; r++)
          for (let c = 0; c < 4; c++) {
            const sum = ffFactors(block, r, c).reduce((s, f) => s + f.contribution, 0);
            expect(sum).toBeCloseTo(block.ff[r]![c]!, 11);
            expect(block.out[r]![c]!).toBeCloseTo(block.x[r]![c]! + block.attn[r]![c]! + sum, 11);
          }
      },
    );
  it('reproduces each cosine with all 96 entries and leaves the trained rows unchanged', () => {
    const m = JSON.parse(readFileSync('public/models/mini/model.json', 'utf8'));
    const file = readFileSync('public/models/mini/weights.bin');
    const model = new MiniTransformer(m, Uint8Array.from(file).buffer);
    for (const word of [' two', ' can', ' before', ' smaller', ' network', ' error']) {
      const id = m.tokens.indexOf(word);
      const a = model.embedding(id);
      expect(a.length).toBe(96);
      for (const near of model.neighbours(word, 5)) {
        const b = model.embedding(near.id);
        expect(
          a.reduce((s, v, i) => s + v * b[i]!, 0) / (Math.hypot(...a) * Math.hypot(...b)),
        ).toBeCloseTo(near.close, 12);
      }
      a.fill(0);
      expect(model.embedding(id)).not.toEqual(a);
    }
    expect(() => model.embedding(-1)).toThrow();
  });
});
