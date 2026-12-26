import { it, expect, describe } from 'vitest';
import en from '../src/data/word-map-en.json';
import zh from '../src/data/word-map-zh.json';
import { open, chunk, SOFTEN } from '../src/lib/retrieve-lab';
import { startNotes, startQuestions } from '../src/lib/retrieve-notes';
import {
  retrieve,
  combined,
  coordinateAdds,
  include,
  makePrompt,
  validRetrieval,
} from '../src/lib/retrieve-study';
describe('a retrieval decision in full', () => {
  it('reconciles every coordinate and both ranking votes for each default question and piece size', () => {
    for (const [locale, data] of [
      ['en', en],
      ['zh', zh],
    ] as const) {
      const known = open(data);
      for (const question of startQuestions[locale])
        for (const size of [1, 2, 3, 4, 5]) {
          const r = retrieve(known, question, chunk(startNotes[locale], size, size - 1), []);
          r.each.forEach((v, i) => {
            expect(coordinateAdds(r.q, v).reduce((s, x) => s + x.term, 0)).toBeCloseTo(
              r.close[i]!,
              12,
            );
            const a = combined(i, r);
            expect(a.words + a.meaning).toBeCloseTo(r.joint[i]!, 12);
            expect(r.joint[i]!).toBeLessThanOrEqual(2 / (SOFTEN + 1));
          });
        }
    }
  });
  it('isolates word removal from prompt text and pairs identical pieces by position', () => {
    const pieces = ['Code 507.', 'Code 507.', 'Code 428.'];
    const q = '507 507',
      lab = open(en);
    const r = retrieve(lab, q, pieces, []);
    expect(r.ranks.words).toEqual([0, 1]);
    expect(r.ranks.meaning).toEqual([]);
    expect(r.bm[0]!.parts).toHaveLength(1);
    expect(include(r.ranks.words, [0], 2)).toEqual([1]);
    expect(makePrompt('Rule', 'Source', 'Question', q, [1], pieces)).toBe(
      'Rule\n\n[Source 1] Code 507.\n\nQuestion: 507 507',
    );
    expect(retrieve(lab, q, pieces, ['507']).ranks.both).toHaveLength(0);
    const empty = retrieve(lab, '???', [], []);
    expect(empty.ranks.both).toEqual([]);
    expect(coordinateAdds(empty.q, empty.q).every((v) => v.term === 0)).toBe(true);
  });
  it('guards the language transition inputs', () => {
    const good = {
      locale: 'zh',
      text: '笔记',
      question: '',
      how: 'both',
      size: 2,
      overlap: 1,
      take: 2,
      muted: [],
      excluded: [0],
      answers: [false],
      phase: 1,
      coordinate: 31,
      inspect: -1,
      setup: {
        books: 1,
        pens: 12,
        limit: 10,
        shop: { pen: 1.2, notebook: 3, freeFrom: 20, delivery: 4 },
        approval: true,
        gullible: false,
        planted: true,
        tools: { search: true, calculate: true, send: false },
      },
    };
    expect(validRetrieval(good)).toBe(true);
    for (const patch of [
      { overlap: 2 },
      { coordinate: 32 },
      { answers: [0] },
      { inspect: 12 },
      { text: 'x'.repeat(6001) },
      { setup: { ...good.setup, limit: 900 } },
      { excluded: ['0'] },
    ])
      expect(validRetrieval({ ...good, ...patch })).toBe(false);
  });
});
