import { describe, it, expect } from 'vitest';
import {
  conversationWindow,
  prepareSum,
  retrieveShop,
  runSum,
} from '../src/lib/assistant-examples';
describe('Retrieval separates ranking from support', () => {
  it('reproduces the three queries and the missing fee', () => {
    const expected = [
      [15, 0, 0],
      [0, 16, 8],
      [0, 3, 15],
      [5, 16, 8],
    ];
    for (const [index, scores] of expected.entries()) {
      const r = retrieveShop(index);
      expect(r.rows.map((row) => row.score)).toEqual(scores);
      expect(r.best?.i).toBe(index < 3 ? index : 1);
      expect(r.hasEvidence).toBe(index !== 3);
    }
  });
  it('does not cite a replacement page or pick a zero', () => {
    expect(retrieveShop(0, 0).best).toBeUndefined();
    expect(retrieveShop(1, 1).best?.i).toBe(2);
    for (let i = 0; i < 4; i++)
      expect(retrieveShop(i, retrieveShop(i).best!.i).hasEvidence).toBe(false);
  });
});
describe('Tool dispatch', () => {
  it('runs only the calculator and keeps the exact tool response', () => {
    const values = prepareSum('32，43 、62  74, 91');
    expect(values).toEqual({
      kind: 'ok',
      numbers: [32, 43, 62, 74, 91],
      running: [32, 75, 137, 211, 302],
      request: 'CALL sum 32 43 62 74 91',
      result: 'RESULT 302',
    });
    expect(runSum('CALL missing 1 2')).toEqual({ kind: 'bad' });
    expect(runSum('RESULT sum 1 2')).toEqual({ kind: 'bad' });
  });
  it('accepts negatives and fractions with explicit precision', () => {
    expect(prepareSum('0 10 0.1 +.20 -0.3 -.000001')).toMatchObject({
      kind: 'ok',
      running: [0, 10, 10.1, 10.3, 10, 9.999999],
    });
    expect(prepareSum('0.000001 -1.000001 1')).toMatchObject({ result: 'RESULT 0' });
    expect(prepareSum('1000000 '.repeat(12))).toMatchObject({ result: 'RESULT 12000000' });
  });
  it('rejects the whole request when a part is bad or too large', () => {
    for (const input of [
      '0x2',
      '?',
      '3 dollars',
      '1e2',
      '.',
      '-0.1234567',
      'Infinity',
      'NaN',
      '09999a',
    ])
      expect(prepareSum('1 ' + input + ' 4')).toEqual({ kind: 'bad' });
    expect(prepareSum('2 '.repeat(13))).toEqual({ kind: 'many' });
    expect(prepareSum('、  ,')).toEqual({ kind: 'empty' });
    expect(prepareSum('-1000000.000001')).toEqual({ kind: 'limit' });
  });
});
for (const [lang, min, max, price, cups] of [
  ['en', 5, 40, 23, 15],
  ['zh', 10, 60, 37, 24],
] as const) {
  it('counts full lines and checks the two evidence boundaries in ' + lang, () => {
    const full = conversationWindow(lang, 4, max);
    expect(full.priceFits).toBe(price);
    expect(full.cupsFit).toBe(cups);
    for (let sent = 1; sent <= 4; sent++)
      for (let room = min; room <= max; room++) {
        const r = conversationWindow(lang, sent, room);
        const kept = r.available.slice(r.cut);
        expect(r.used).toBeLessThanOrEqual(room);
        expect(r.used).toBe(kept.reduce((a, b) => a + b.size, 0));
        if (r.cut > 0) expect(r.used + r.available[r.cut - 1]!.size).toBeGreaterThan(room);
        expect(kept.at(-1)?.who).toBe('User');
        expect(kept.some((t) => t.text.includes('6'))).toBe(r.price);
        expect(kept.some((t) => t.text.includes('84'))).toBe(r.cups);
        if (sent === 4) {
          expect(r.price).toBe(room >= price);
          expect(r.cups).toBe(room >= cups);
        }
      }
  });
}
