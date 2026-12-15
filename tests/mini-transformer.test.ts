import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { MiniTransformer, halfToFloat, nextTokens } from '../src/lib/mini-transformer';

const manifest = JSON.parse(readFileSync('public/models/mini/model.json', 'utf8'));
const file = readFileSync('public/models/mini/weights.bin');
const model = new MiniTransformer(
  manifest,
  file.buffer.slice(file.byteOffset, file.byteOffset + file.byteLength) as ArrayBuffer,
);
const reference: { text: string; ids: number[]; logits: number[]; attention: number[][][][] }[] =
  JSON.parse(readFileSync('tests/fixtures/mini-reference.json', 'utf8'));

describe('mini transformer', () => {
  it('decodes half precision', () => {
    expect([0x3c00, 0xc000, 0x0001, 0x3555].map(halfToFloat)).toEqual([
      1,
      -2,
      2 ** -24,
      0.333251953125,
    ]);
  });
  it.each(reference)('matches PyTorch on "$text"', ({ text, ids, logits, attention }) => {
    expect(model.encode(text)).toEqual(ids);
    const trace = model.run(ids);
    logits.forEach((v, i) => expect(Math.abs(trace.logits[i]! - v)).toBeLessThan(1e-3));
    attention.forEach((layer, l) =>
      layer.forEach((head, h) =>
        head.forEach((row, t) =>
          row.forEach((w, s) =>
            expect(Math.abs(trace.layers[l]!.heads[h]!.weights[t]![s]! - w)).toBeLessThan(1e-4),
          ),
        ),
      ),
    );
  });
  it('never reads a later token', () => {
    const ids = reference[0]!.ids;
    const short = model.run(ids.slice(0, -1)).layers.at(-1)!.guess;
    model
      .run(ids)
      .layers.at(-1)!
      .guess.slice(0, -1)
      .forEach((g, i) => expect(g).toEqual(short[i]));
  });
  it('changes the output when a head is switched off', () => {
    const ids = reference[0]!.ids;
    expect(model.run(ids, new Set(['0.0'])).logits).not.toEqual(model.run(ids).logits);
  });
  it('applies temperature and top-k', () => {
    expect(nextTokens([1, 3, 2], 0, 3)[0]).toEqual({ id: 1, p: 1 });
    const two = nextTokens([1, 3, 2], 1, 2);
    expect(two.map((t) => t.id)).toEqual([1, 2]);
    expect(two[0]!.p + two[1]!.p).toBeCloseTo(1);
    expect(two[0]!.p).toBeCloseTo(1 / (1 + Math.exp(-1)));
  });
});
