import { describe, it, expect } from 'vitest';
import { renderToString } from 'katex';
import { compareRun, workFor, type WorkPicture } from '../src/lib/recall';
import { recallAlt } from '../src/lib/recall-alt';
import { lessonOrder } from '../src/data/lessons';
import {
  corpora,
  readData,
  createModel,
  promptTokens,
  measure,
  trainOne,
  forward,
} from '../src/lib/tiny-gpt';

const all = [...lessonOrder.map(({ lesson }) => lesson.id), 'kv-cache', 'train-gpt'];
function picture<T extends WorkPicture['type']>(id: string, type: T, x?: number) {
  const v = workFor(id, 'en', x).picture;
  if (v.type !== type) throw Error(id);
  return v as Extract<WorkPicture, { type: T }>;
}
const bars = (key: string, x?: number) => picture(key, 'bars', x).values;
const slots = (key: string, x?: number) => picture(key, 'slots', x).values;
function check(d: WorkPicture) {
  if (d.type === 'bars') {
    expect(d.labels.length).toBe(d.values.length);
    expect(d.values.every((n) => n >= 0 && n <= d.limit + 1e-12)).toBeTruthy();
  } else if (d.type === 'slots') {
    expect(d.labels.length).toBe(d.values.length);
    expect(d.active.every((i) => i >= 0 && i < d.values.length)).toBeTruthy();
  } else if (d.type === 'curve') {
    expect(d.x >= d.low && d.x <= d.high).toBeTruthy();
    const y = d.f(d.x);

    if (y === -Infinity && d.x === 0) {
      expect(d.low).toBe(0);
      return;
    }
    expect(y >= d.min && y <= d.max).toBeTruthy();
  } else if (d.type === 'flow' || d.type === 'layers') {
    expect(d.names).toHaveLength(3);
    expect(d.values).toHaveLength(3);
  } else if (d.type === 'steps') expect(d.active >= 0 && d.active < 4).toBeTruthy();
}
describe('Worked examples in the two languages', () => {
  it('renders identical, finite TeX in both languages, retaining the plain working for live announcements', () => {
    let frames = 0,
      questions = 0;
    for (const id of all)
      for (const k of [id + '-1', id + '-2']) {
        const w = workFor(k, 'en');
        if (!w.tex) {
          expect(workFor(k, 'zh').tex).toBeUndefined();
          continue;
        }
        questions++;
        for (let i = 0; i <= Math.round((w.max - w.min) / w.step); i++) {
          const x = Number((w.min + i * w.step).toFixed(8));
          const en = workFor(k, 'en', x),
            zh = workFor(k, 'zh', x);
          expect(en.tex, k).toEqual(zh.tex);
          for (const tex of [en.tex!.rule, en.tex!.value]) {
            expect(tex, k).not.toMatch(/undefined|NaN|Infinity|[0-9]e[+-]\d|\[object/);
            const html = renderToString(tex, {
              strict: 'error',
              trust: false,
              maxExpand: 300,
              maxSize: 15,
            });
            expect(html, k).toContain('<annotation');
          }
          frames++;
        }
      }
    expect([questions, frames]).toEqual([72, 754]);
    expect(workFor('backprop-1', 'en', 4).tex!.value).toContain('=192');
    expect(workFor('no-peeking-2', 'en', 1).tex!.rule).toContain(String.raw`-\infty`);
    expect(workFor('sampling-2', 'en', 0.1).tex!.value).toContain(String.raw`\times10`);
    expect(workFor('exp-log-2', 'zh', 0).tex!.rule).toContain(String.raw`\notin`);
    for (const [i, label] of [
      [0, 1],
      [1, 1001],
      [13, 13001],
      [14, 14000],
    ] as const)
      expect(workFor('train-tiny-gpt-1', 'zh', i).value).toBe(String(label));
  });
  it('covers distinct paired examples, all slider positions and ten kinds of drawing', () => {
    const kinds = new Set<string>();
    let n = 0;
    expect(new Set(all).size).toBe(47);
    for (const id of all) {
      expect(workFor(id + '-1', 'en').proof, id).not.toBe(workFor(id + '-2', 'en').proof);
      for (const k of [id + '-1', id + '-2']) {
        const w = workFor(k, 'en');
        expect(w.max).toBeGreaterThan(w.min);
        for (const invalid of [w.min - w.step, w.max + w.step, w.min + w.step / 2, NaN, Infinity])
          expect(workFor(k, 'en', invalid).x, k).toBe(w.start);
        for (let i = 0; i <= Math.round((w.max - w.min) / w.step); i++) {
          const x = Number((w.min + i * w.step).toFixed(8));
          const en = workFor(k, 'en', x),
            zh = workFor(k, 'zh', x);
          for (const [v, lang] of [
            [en, 'en'],
            [zh, 'zh'],
          ] as const) {
            expect(v.x, k).toBe(x);
            expect(
              [v.label, v.answer, v.hint, v.proof, v.text, v.value].every(
                (a) => a.trim().length > 0,
              ),
              k,
            ).toBeTruthy();
            for (const show of [true, false])
              expect(recallAlt(v.picture, lang, show), k).not.toMatch(
                /NaN|Infinity|\[object Object\]|\bnull\b/,
              );
            expect(JSON.stringify(v), k).not.toMatch(/NaN|Infinity|\[object Object\]/);
            check(v.picture);
          }
          expect(zh.picture.type, k).toBe(en.picture.type);
          expect(zh.answer, k).toMatch(/[\u3400-\u9FFF]/);
          expect(zh.proof.match(/\d+(?:\.\d+)?/g), k).toEqual(en.proof.match(/\d+(?:\.\d+)?/g));
          if (en.picture.type === 'bars' && zh.picture.type === 'bars')
            expect(zh.picture.values).toEqual(en.picture.values);
          kinds.add(en.picture.type);
          n++;
        }
      }
    }
    expect(n).toBe(868);
    expect(kinds.size).toBe(10);
    expect(() => workFor('missing-1', 'en')).toThrow();
  });
  it('distinguishes expression and string, assignment and comparison, print and return', () => {
    expect(workFor('first-code-1', 'en', 0).proof).toBe('print(2 + 3) → 5');
    expect(workFor('first-code-1', 'en', 1).proof).toBe('print("2 + 3") → 2 + 3');
    expect(slots('decisions-2', 0).at(-1)).toBe('SyntaxError');
    expect(slots('decisions-2', 1).at(-1)).toBe('True');
    expect(slots('functions-1', 0)).toEqual(['10', 'None', 'TypeError']);
    expect(slots('functions-1', 1)).toEqual(['—', '10', '11']);
    expect(slots('training-loop-2', 2)).toEqual(['0.189', '−0.523', '−0.413']);
    expect(slots('training-loop-2', 7)).toEqual(['0.001', '0.299', '−0.274']);
  });
  it('uses the tangent and secant of a quadratic and flags log(0)', () => {
    for (let k = 0; k <= 4; k++) {
      const p = picture('derivatives-2', 'curve', k),
        h = p.secant!;
      expect(h).toBeCloseTo(10 ** -k, 11);
      expect(p.slope).toBe(6);
      expect((p.f(3 + h) - p.f(3)) / h).toBeCloseTo(6 + h, 8);
    }
    expect(workFor('exp-log-2', 'en', 0).proof).toContain('undefined');
    expect(workFor('probability-1', 'en', 0).proof).toContain('0 / 2');
    expect(workFor('probability-2', 'en', 3).proof).toContain('5 / 10');
  });
  it('compares sign, length, and squared loss gradients against finite differences', () => {
    for (const a of [0.0001, 0.001, 0.003]) {
      const [minus, base, plus] = bars('gradient-descent-2', a);
      expect(plus!).toBeGreaterThan(base!);
      expect(minus! < base!).toBe(a < 2 / 900);
    }
    for (let w = 1; w <= 4; w += 0.25) {
      const y = (u: number) => (2 * w * u - 20) ** 2;
      const diff = (y(4 + 1e-5) - y(4 - 1e-5)) / 2e-5;
      const scene = picture('backprop-1', 'layers', w);
      expect(scene.weights?.[0]).toBe(8 * (8 * w - 20));
      expect(Number(workFor('backprop-1', 'en', w).proof.split(' = ').at(-1))).toBeCloseTo(diff, 6);
    }
    expect(workFor('backprop-2', 'zh', 0).proof.endsWith('48')).toBeTruthy();
    expect(workFor('backprop-2', 'zh', 1).proof.endsWith('48')).toBeTruthy();
  });
  it('matches the truth table, shared filter and long memory attenuation', () => {
    for (let i = 0; i < 4; i++) expect(picture('layers-1', 'fork', i).out).toBe([0, 1, 1, 0][i]);
    for (let i = 0; i <= 3; i++) {
      const { a, b, value } = picture('images-2', 'grid', i);
      expect(a.flat().reduce((v, x, k) => v + x * b.flat()[k]!, 0)).toBe(Number(value));
    }
    expect(bars('sequences-2', 20).at(-1)).toBe(1 / 1048576);
  });
  it('feeds tokens back one at a time, and separates scores, values, and masked entries', () => {
    const s = slots('next-word-2', 7);
    // The final draw 0.94 exceeds the cat threshold 2 / 3.
    expect(s).toEqual(['the', 'cat', 'sat', 'on', 'the', 'mat', 'the', 'mat']);
    for (let i = 1; i < 7; i++) expect(slots('next-word-2', i)).toEqual(s.slice(0, i + 1));
    expect(bars('attention-2', 0)[0]).toBe(0);
    expect(bars('attention-2', 0)[2]).toBe(0.5);
    expect(bars('qkv-1', 1)).toEqual([0.5, 0.5]);
    expect(bars('qkv-2', 1)[1]!).toBeLessThan(bars('qkv-2', 0)[1]!);
    expect(bars('no-peeking-1', 1).slice(2)).toEqual([0, 0]);
    expect(bars('no-peeking-1', 0)[2]).toBeCloseTo(1 / (Math.exp(2) + Math.E + 2), 10);
    for (let i = 1; i <= 4; i++)
      expect(bars('no-peeking-2', i).slice(i)).toEqual(Array(4 - i).fill(0));
    expect(bars('limits-1', 5)[1]!).toBeGreaterThan(0.95);
  });
  it('shows the same KV byte counts and distinguishes the two page append cases', () => {
    for (let n = 128; n <= 2048; n += 128)
      expect(bars('kv-cache-1', n)).toEqual([n / 256, n / 256]);
    expect(slots('kv-cache-2', 4)).toEqual(['0', '0 → 1']);
    expect(slots('kv-cache-2', 6)).toEqual(['0 → 1', '0 → 2']);
    expect(slots('kv-cache-2', 8)).toEqual(['0 → 1', '0 → 1 → 2']);
  });
  it('reproduces every recorded color comparison and validation loss from the trainer', () => {
    const data = readData(corpora[0]!);
    if (typeof data === 'string') throw Error(data);
    const model = createModel(data.vocab.length);
    const chance = (color: string) =>
      forward(model, promptTokens(data, color + ' ball rolls')!).probabilities.at(-1)![
        data.vocab.indexOf('away')
      ]!;
    for (let i = 0; i <= 40; i++) {
      if (i > 0) trainOne(model, data.train, 0.03);
      if (i % 5) continue;
      const { train, test } = measure(model, data);
      const actual = [i, chance('red'), chance('blue'), test, train];
      actual.forEach((x, j) => expect(x).toBeCloseTo(compareRun[i / 5]![j]!, 9));
      expect(bars('train-gpt-2', i)[1]).toBeCloseTo(test, 9);
    }
  });
});
