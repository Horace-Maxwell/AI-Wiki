import { expect, it, describe } from 'vitest';
import type { Question } from '../src/lib/lesson-questions';
import {
  answerAt,
  firstRight,
  deal,
  markTicket,
  ordered,
  recoverRound,
  reviewLength,
} from '../src/lib/review-round';
import { today } from '../src/lib/progress';
const pool: Question[] = Array.from({ length: 20 }, (_, i) => ({
  key: 'q-' + i,
  lesson: 'q',
  question: 'Question ' + i,
  options: [0, 1, 2].map((n) => ({ text: String(n), why: 'reason', right: n === i % 3 })),
}));
const bank = new Map(pool.map((q) => [q.key, q]));
const repeat = () => 0.2;
describe('Lesson review rounds', () => {
  it('keeps the earliest due questions and rotates new ones before future reviews', () => {
    const start = today();
    const list = pool.map((q) => q.key);
    const r = deal(
      pool,
      'q',
      { 'q-0': [0, start - 2], 'q-1': [0, start - 1], 'q-2': [3, start + 5] },
      repeat,
    );
    const keys = r.tickets.map((t) => t.key);
    expect(keys).toHaveLength(reviewLength);
    expect(new Set(keys).size).toBe(reviewLength);
    expect(keys).toEqual(expect.arrayContaining(['q-0', 'q-1']));
    expect(keys).not.toContain('q-2');
    expect(pool.map((q) => q.key)).toEqual(list);
    for (const row of r.tickets) {
      const q = bank.get(row.key)!;
      expect([...row.order].sort()).toEqual([0, 1, 2]);
      expect(ordered(q, row)[answerAt(row, q)]!.right).toBe(true);
    }
    expect(deal(pool.slice(0, 1), 'q', {}, repeat).tickets).toHaveLength(1);
  });
  it('restores a translated shuffle after correcting an answer without changing first-try credit', () => {
    let r = deal(pool.slice(0, 3), 'due', {}, repeat);
    const a = r.tickets[0]!,
      q = bank.get(a.key)!,
      b = r.tickets[1]!;
    const right = answerAt(a, q);
    r = markTicket(r, [(right + 1) % 3, right], 1.25, true);
    expect(a.tried).toEqual([]);
    expect(firstRight(r.tickets[0]!, q)).toBe(false);
    r = markTicket({ ...r, at: 1 }, [answerAt(b, bank.get(b.key)!)], 0.5, false);
    expect(firstRight(r.tickets[1]!, bank.get(b.key)!)).toBe(true);
    const alt = new Map(
      pool.map((q) => [
        q.key,
        { ...q, options: q.options.map((o) => ({ ...o, text: '选项' + o.text })) },
      ]),
    );
    const restored = recoverRound(JSON.parse(JSON.stringify(r)), alt)!;
    expect(restored.tickets[0]).toEqual(r.tickets[0]);
    expect(restored.at).toBe(1);
    expect(restored.tickets[1]).toEqual(r.tickets[1]);
    expect(ordered(alt.get(a.key)!, restored.tickets[0]!)[right]!.text).toMatch(/^选项/);
  });
  it('ignores malformed or stale hands, impossible attempts and unknown question keys', () => {
    const r = deal(pool, 'llm', {}, repeat);
    const [a, b] = r.tickets;
    const good = answerAt(a!, bank.get(a!.key)!);
    for (const raw of [
      false,
      [],
      null,
      'x',
      {},
      { ...r, queue: '..' },
      { ...r, at: 0.5 },
      { ...r, at: -1 },
      { ...r, at: 1 },
      { ...r, at: 9 },
      ...[
        [],
        [null],
        [a, a],
        [{ ...a, key: 'gone' }],
        [{ ...a, order: [0, 0, 2] }],
        [{ ...a, order: [0, 1] }],
        [{ ...a, tried: [good, good] }],
        [{ ...a, tried: [3] }],
        [{ ...a, tried: [good, (good + 1) % 3] }],
        [a, { ...b, tried: [1] }],
      ].map((tickets) => ({ ...r, tickets })),
    ])
      expect(recoverRound(raw, bank)).toBeUndefined();
    expect(
      recoverRound({ ...r, tickets: [{ ...a, x: Infinity, revealed: true }] }, bank)?.tickets[0],
    ).toMatchObject({ x: undefined, revealed: false });
  });
  it('supports the last result and a clean one-item retry', () => {
    const r = deal(pool.slice(0, 1), 'start', {}, repeat);
    const a = r.tickets[0]!;
    const done = { ...markTicket(r, [answerAt(a, pool[0]!)], 1, true), at: 1 };
    expect(recoverRound(done, bank)).toEqual(done);
    expect(deal([bank.get(a.key)!], 'retry', {}, repeat).tickets[0]?.tried).toEqual([]);
  });
});
