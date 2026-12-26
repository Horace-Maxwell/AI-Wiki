import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { MiniTransformer } from '../src/lib/mini-transformer';
import { homePrediction } from '../src/lib/home-prediction';
import {
  affineQuantize,
  groupOf,
  kvBytes,
  latentCheck,
  newPool,
  pageNumber,
  pageStats,
  resolveSlot,
  restorePages,
  updatePages,
} from '../src/lib/kv-lab';
const manifest = JSON.parse(readFileSync('public/models/mini/model.json', 'utf8'));
const bytes = readFileSync('public/models/mini/weights.bin');
const model = new MiniTransformer(
  manifest,
  bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) as ArrayBuffer,
);
describe('decoding and KV memory', () => {
  it('checks all logits at each prefix and reaches the last possible position', () => {
    const ids = model.encode('the model predicts the next word');
    const append = model.decoder();
    ids.forEach((id, i) => {
      const { logits, length, bytes } = append(id);
      expect(length).toBe(i + 1);
      expect(bytes).toBe((i + 1) * 2 * 3 * 96 * 4);
      expect(logits).toEqual(model.run(ids.slice(0, i + 1)).logits);
    });
    while (ids.length < manifest.config.context - 1) {
      ids.push(1);
      append(1);
    }
    expect(append(2).logits).toEqual(model.run([...ids, 2]).logits);
    expect(() => append(2)).toThrow();
    expect(() => model.decoder()(-1)).toThrow();
  });
  it('preserves the raw generated IDs even at a boundary the tokenizer would merge', () => {
    const ids = [...model.encode('a'), ...model.encode('b')];
    expect(homePrediction(model, ids)!.ids).toEqual(ids);
    expect(homePrediction(model, []) === null).toBe(true);
    expect(homePrediction(model, ids)!.guesses.reduce((s, g) => s + g.p, 0)).toBeCloseTo(1, 5);
  });
  it('compares ideal storage and only groups whole query heads', () => {
    expect([8, 2, 1].map((n) => kvBytes(32768, n) / 2 ** 20)).toEqual([512, 128, 64]);
    expect(kvBytes(65536, 1)).toBe(kvBytes(32768, 2));
    expect(Array.from({ length: 8 }, (_, i) => groupOf(i, 2))).toEqual([0, 0, 0, 0, 1, 1, 1, 1]);
    expect(() => groupOf(8, 3)).toThrow();
    expect(() => kvBytes(-1, 4)).toThrow();
  });
  it('forks without allocation, copies only a partial tail, then reclaims it', () => {
    const original = newPool();
    const fork = updatePages(original, 0, 'fork');
    expect(pageStats(fork)).toEqual({ pages: 2, slots: 6, logical: [6, 6], unused: 2, saved: 2 });
    const extra = updatePages(fork, 1);
    expect(extra.event).toBe('copy');
    expect(pageStats(extra)).toEqual({ pages: 3, slots: 9, logical: [6, 7], unused: 3, saved: 1 });
    expect(extra.slots[1]).toEqual([5, 6]);
    expect(extra.slots[2]).toEqual([5, 6, -7]);
    const finish = updatePages(extra, 1, 'finish');
    expect(pageStats(finish)).toEqual(pageStats(original));
    expect(finish.slots[2]).toEqual([]);
    expect(pageStats(original).logical).toEqual([6, 0]);
    const exact = updatePages(newPool(2), 0, 'fork');
    expect(updatePages(exact, 1).event).toBe('grow');
  });
  it('never aliases physical blocks when both requests fill their context', () => {
    let s = updatePages(newPool(2, 1), 0, 'fork');
    for (let n = 0; n < 27; n++) for (const i of [0, 1] as const) s = updatePages(s, i);
    expect(pageStats(s)).toEqual({ pages: 24, slots: 48, logical: [24, 24], unused: 0, saved: 0 });
    expect(new Set(s.map.flat().map(pageNumber)).size).toBe(24);
  });
  it('reassociates the latent projection exactly for binary fractions', () => {
    for (let i = -16; i <= 16; i++)
      for (let j = -16; j <= 16; j++) {
        const { direct, absorbed } = latentCheck(i / 8, j / 8);
        expect(direct).toBe(absorbed);
      }
  });
  it('uses explicit metadata overhead and never rounds past half a bin', () => {
    expect(affineQuantize([4, 4, 4], 2).error).toBe(0);
    for (const bits of [2, 4, 8]) {
      const q = affineQuantize([-0.2, -0.45, 1, 0.7, 4.5, -1], bits);
      expect(q.error).toBeLessThanOrEqual(q.scale / 2 + 1e-12);
      expect(q.bytes).toBe(Math.ceil((6 * bits) / 8) + 8);
    }
  });
});

describe('reading a single key inside a real cache', () => {
  it('inspects every head and coordinate of every prefix, without leaking writable vectors', () => {
    const ids = model.encode('the model predicts');
    const append = model.decoder();
    const frames = ids.map(append);
    let count = 0;
    for (const [t, frame] of frames.entries()) {
      const { layers } = model.run(ids.slice(0, t + 1));
      layers.forEach((layer, l) =>
        layer.heads.forEach((head, h) => {
          head.k.forEach((key, j) =>
            key.forEach((k, d) => {
              const cell = frame.inspect(l, h, j, d);
              expect(cell).toEqual({ key: k, value: head.v[j]![d]! });
              count += 2;
              cell.key += 1;
              expect(frame.inspect(l, h, j, d).key).toBe(k);
            }),
          );
        }),
      );
      expect(() => frame.inspect(0, 0, t + 1, 0)).toThrow(RangeError);
    }
    expect(count).toBe((2 * 3 * 96 * ids.length * (ids.length + 1)) / 2);
    for (const [l, h, j, d] of [
      [3, 0, 0, 0],
      [0, 4, 0, 0],
      [0, 0, 0, 24],
      [0, 0, -1, 0],
      [0.5, 0, 0, 1],
    ]) {
      expect(() => frames[0]!.inspect(l!, h!, j!, d!)).toThrow(RangeError);
    }
  });
  it('resolves every valid token before and after a fork, write and release', () => {
    for (const size of [2, 4, 8])
      for (let n = 1; n <= 16; n++) {
        const initial = newPool(size, n),
          fork = updatePages(initial, 0, 'fork'),
          write = updatePages(fork, 1),
          end = updatePages(write, 1, 'finish');
        const timeline = [initial, fork, write, end];
        expect(restorePages(JSON.parse(JSON.stringify(timeline)))).toEqual(timeline);
        for (const pool of timeline) {
          const info = pageStats(pool);
          for (const r of [0, 1] as const) {
            for (let j = 0; j < info.logical[r]!; j++) {
              const pos = resolveSlot(pool, r, j);
              expect(pos.block).toBe(Math.floor(j / size));
              expect(pos.offset).toBe(j % size);
              expect(pos.token).toBe(r && j === n ? -(n + 1) : j + 1);
              if (pool === fork) expect(pos.shared).toBe(true);
              if (pool === write) expect(pos.shared).toBe(j < n - (n % size));
              expect(pool.slots[pos.page]![pos.offset]).toBe(pos.token);
            }
            expect(() => resolveSlot(pool, r, info.logical[r]!)).toThrow(RangeError);
          }
        }
      }
    const template = newPool();
    for (const bad of [
      null,
      [],
      [{}],
      [{ ...template, map: [[], []] }],
      [{ ...template, map: [[991], []] }],
      [{ ...template, slots: [[1, 4], []] }],
      Array(122).fill(template),
    ]) {
      expect(restorePages(bad)).toBeUndefined();
    }
  });
});
