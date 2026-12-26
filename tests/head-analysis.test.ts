import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { MiniTransformer } from '../src/lib/mini-transformer';
import {
  inspectRow,
  weightedValue,
  headShares,
  headArcs,
  activeShare,
  normalizedPrompt,
  normalizeState,
  keepSelection,
  restoreSelection,
} from '../src/lib/head-analysis';
const manifest = JSON.parse(readFileSync('public/models/mini/model.json', 'utf8'));
const file = readFileSync('public/models/mini/weights.bin');
const model = new MiniTransformer(manifest, Uint8Array.from(file).buffer);
const ids = model.encode('a model can predict the next');
describe('Transformer walkthrough', () => {
  it('agrees with the actual projection inputs at all 24 coordinates, all positions, 12 heads, including interventions', () => {
    expect(ids.length).toBe(6);
    for (const off of [new Set<string>(), new Set(['0.0', '0.1', '0.2', '0.3', '2.3'])]) {
      const trace = model.run(ids, off);
      trace.layers.forEach((layer, i) =>
        layer.heads.forEach((head, h) => {
          head.weights.forEach((row, t) => {
            const muted = off.has(`${i}.${h}`);
            const selected = headShares(layer, i, i, h, t, off);
            expect(selected.disabled).toBe(muted);
            expect(selected.weights).toEqual(row);
            expect(row.slice(t + 1).every((x) => x === 0)).toBe(true);
            const v = Array.from({ length: 24 }, (_, d) => weightedValue(head, t, d, muted).actual);
            expect(v).toEqual(Array.from(layer.joined[t]!.slice(h * 24, h * 24 + 24)));
            expect(activeShare(row).weight).toBe(Math.max(...row));
            expect(
              headArcs(row, t, 106.5).every(
                (a) => a.i <= t && a.weight >= 0.004 && !/NaN|Infinity/.test(a.path),
              ),
            ).toBe(true);
          });
        }),
      );
    }
  });
  it('rebuilds each causal prefix with the same dot, stable shift, normalization and float32 sum', () => {
    const trace = model.run(ids);
    let n = 0;
    for (const layer of trace.layers)
      for (const head of layer.heads) {
        for (const [i, row] of head.weights.entries()) {
          for (let d = 0; d < 24; d++) {
            const p = inspectRow(head, i, 0, d);
            expect(p.dots).toEqual(head.scores[i]!.slice(0, i + 1));
            expect(p.weights).toEqual(row.slice(0, i + 1));
            expect(p.result).toBe(weightedValue(head, i, d).raw);
            expect(p.partition).toBeGreaterThanOrEqual(1);
            expect(p.partition).toBeLessThanOrEqual(i + 1);
            n++;
          }
        }
      }
    expect(n).toBe(1728);
  });
  it('a changed query moves all its comparisons without touching the head or leaking the future', () => {
    const head = model.run(ids).layers[1]!.heads[2]!;
    const snapshot = structuredClone(head);
    for (const delta of [-4, -0.1, 0, 1, 4])
      for (const i of [0, 1, 4, 5])
        for (const d of [0, 13, 23]) {
          const p = inspectRow(head, i, i, d, delta);
          const q = head.q[i]!.slice();
          q[d]! += delta;
          const raw = head.k
            .slice(0, i + 1)
            .map((k) =>
              Math.exp(
                Array.from(k, (x, j) => x * q[j]!).reduce((s, x) => s + x, 0) / Math.sqrt(24),
              ),
            );
          const den = raw.reduce((s, x) => s + x, 0);
          expect(p.weight).toBeCloseTo(raw[i]! / den, 13);
          p.weights.forEach((w, j) => expect(w).toBeCloseTo(raw[j]! / den, 13));
          expect(p.contribution).toBeCloseTo((raw[i]! / den) * head.v[i]![d]!, 12);
          expect(p.weights).toHaveLength(i + 1);
          expect(p.weights.reduce((s, x) => s + x, 0)).toBeCloseTo(1, 14);
        }
    expect(head).toEqual(snapshot);
    for (const args of [
      [0, 1, 0, 0],
      [0, -1, 0, 0],
      [1, 0, 24, 0],
      [2, 0, 0, 5],
      [2, 0, 0, NaN],
      [6, 0, 1, 0],
    ]) {
      expect(() => inspectRow(head, args[0]!, args[1]!, args[2]!, args[3]!)).toThrow(RangeError);
    }
  });
  it('averages only enabled heads in other layers and shows zero with all muted', () => {
    const trace = model.run(ids);
    const off = new Set(['0.0', '0.1', '0.2']);
    const layer = trace.layers[0]!;
    expect(headShares(layer, 0, 1, 0, 2, off).weights).toEqual(layer.heads[3]!.weights[2]);
    off.add('0.3');
    const x = headShares(layer, 0, 1, 0, 2, off);
    expect(x.live).toEqual(0);
    expect(x.weights).toEqual(ids.map(() => 0));
    expect(x.disabled).toBe(true);
    expect(headArcs([0, 0.003, 0.004, 0.993], 3, 100).map((a) => a.i)).toEqual([2, 3]);
  });
  it('handles invalid selectors and interrupted locale switches', () => {
    expect(normalizedPrompt('A   Model   ')).toBe('a model');
    expect(
      normalizeState(
        new URLSearchParams('layer=4&off=0.4,0.1,2.3,a&position=-1&head=2.5&phase=mlp'),
        3,
        4,
      ),
    ).toEqual({
      start: 0,
      selected: 0,
      off: new Set(['0.1', '2.3']),
      mlp: true,
      position: undefined,
    });
    let raw = '';
    const storage = {
      setItem: (_k: string, v: string) => {
        raw = v;
      },
      getItem: () => raw,
      removeItem: () => {
        raw = '';
      },
    } as unknown as Storage;
    const s = {
      text: 'a MODEL',
      sequence: ids,
      added: 2,
      initial: 'a',
      dim: 23,
      source: 2,
      visible: true,
      delta: -2.6,
    };
    keepSelection(storage, s);
    expect(restoreSelection(storage, 2048, 24)).toEqual(s);
    expect(restoreSelection(storage, 2048, 24)).toBeUndefined();
    for (const p of [
      { dim: 24 },
      { delta: 4.1 },
      { delta: 0.125 },
      { delta: null },
      { sequence: [-1] },
      { sequence: [2048, 0, 1] },
      { added: ids.length },
      { source: NaN },
      { visible: 1 },
    ]) {
      keepSelection(storage, { ...s, ...p } as typeof s);
      expect(restoreSelection(storage, 2048, 24)).toBeUndefined();
    }
    raw = 'bad';
    expect(restoreSelection(storage, 2048, 24)).toBeUndefined();
  });
});
