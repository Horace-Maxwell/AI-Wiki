import { describe, expect, it } from 'vitest';
import en from '../src/data/word-map-en.json';
import zh from '../src/data/word-map-zh.json';
import { startNotes, startQuestions } from '../src/lib/retrieve-notes';
import {
  byWords,
  chunk,
  cosine,
  cut,
  embed,
  flatten,
  fuse,
  open,
  pairs,
  ranking,
  runTask,
  type Setup,
} from '../src/lib/retrieve-lab';

const maps = { en: open(en), zh: open(zh) };
describe('finding notes', () => {
  it('finds what the page promises: meaning for a reworded question, words for a code', () => {
    for (const l of ['en', 'zh'] as const) {
      const notes = startNotes[l].split('\n\n').map((n) => cut(maps[l], n));
      const ask = (q: string) => {
        const w = cut(maps[l], q);
        const e = embed(maps[l], w);
        return {
          words: ranking(byWords(w, notes).map((x) => x.score)),
          meaning: ranking(notes.map((n) => cosine(e, embed(maps[l], n)))),
        };
      };
      const answers = [4, 7, l === 'en' ? 5 : 2, 0];
      startQuestions[l].forEach((q, i) => {
        const r = ask(q);
        expect(i === 1 ? r.words[0] : r.meaning[0], q).toBe(answers[i]);
      });
      expect(ask(startQuestions[l][0]!).words[0]).not.toBe(4);
    }
  });
  it('gives the BM25 score worked out by hand', () => {
    const notes = [
      ['cat', 'sat'],
      ['dog', 'sat', 'sat', 'down'],
    ];
    const [a, b] = byWords(['sat', 'sat', 'cat'], notes);
    const rareSat = Math.log(1 + 0.5 / 2.5);
    expect(b!.score).toBeCloseTo((rareSat * 2 * 2.2) / (2 + 1.2 * (0.25 + (0.75 * 4) / 3)), 12);
    expect(a!.score).toBeCloseTo(
      ((rareSat + Math.log(2)) * 2.2) / (1 + 1.2 * (0.25 + (0.75 * 2) / 3)),
      12,
    );
  });
  it('splits a cosine into word pairs that add up to it', () => {
    const [a, b] = ['A model learns from data.', 'The network fits training examples.'].map((s) =>
      embed(maps.en, cut(maps.en, s)),
    );
    expect(pairs(maps.en, a!, b!).reduce((s, p) => s + p.adds, 0)).toBeCloseTo(cosine(a!, b!), 10);
    expect(cosine(a!, a!)).toBeCloseTo(1, 10);
  });
  it('cuts Chinese into known words and keeps codes whole', () => {
    expect(cut(maps.zh, '过拟合的模型 v4.2')).toEqual(['过拟合', '的', '模型', 'v', '4.2']);
  });
  it('puts notes about the same thing close together on the flat map', () => {
    const t = [
      'image pixel video',
      'picture image crop',
      'reward policy action',
      'agent reward policy',
    ];
    const p = flatten(t.map((x) => embed(maps.en, cut(maps.en, x))));
    const d = (i: number, j: number) => Math.hypot(p[i]![0] - p[j]![0], p[i]![1] - p[j]![1]);
    expect(d(0, 1)).toBeLessThan(d(0, 2));
    expect(d(2, 3)).toBeLessThan(d(1, 3));
  });
  it('joins rankings and cuts texts into overlapping pieces', () => {
    expect(fuse(3, [[0, 1], [1]])).toEqual([1 / 61, 1 / 62 + 1 / 61, 0]);
    expect(chunk('A 4.2 b. C! D? E', 2, 1)).toEqual(['A 4.2 b. C!', 'C! D?', 'D? E']);
    expect(chunk('甲。乙。\n\n丙。', 2, 0)).toEqual(['甲。乙。', '丙。']);
  });
});

const setup: Setup = {
  books: 4,
  pens: 3,
  shop: { notebook: 3.5, pen: 1.2, delivery: 4, freeFrom: 30 },
  tools: { search: true, calculate: true, send: true },
  planted: false,
  gullible: false,
  approval: true,
  limit: 10,
};
describe('the loop', () => {
  it('waits for a yes before sending and gets the sum right', () => {
    expect(runTask(setup).end).toBe('waiting');
    const r = runTask(setup, [true]);
    expect(r.end).toBe('done');
    expect(r.total).toBe(21.6);
    expect(runTask(setup, [false]).end).toBe('refused');
    expect(runTask({ ...setup, books: 10 }, [true]).total).toBe(38.6);
  });
  it('stops at a missing tool and at the limit', () => {
    expect(runTask({ ...setup, tools: { ...setup.tools, calculate: false } }).missing).toBe(
      'calculate',
    );
    expect(runTask({ ...setup, limit: 3 }).end).toBe('limit');
  });
  it('leaks only if it obeys the note and nobody stops it', () => {
    const trap = { ...setup, planted: true };
    expect(runTask(trap, [true]).leaked).toBe(false);
    expect(runTask({ ...trap, gullible: true, approval: false }).leaked).toBe(true);
    const stopped = runTask({ ...trap, gullible: true }, [false, true]);
    expect([stopped.leaked, stopped.end]).toEqual([false, 'done']);
    expect(runTask({ ...trap, gullible: true }, [true, true]).leaked).toBe(true);
  });
});
