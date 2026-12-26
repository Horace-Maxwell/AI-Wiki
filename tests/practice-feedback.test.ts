import { expect, describe, it } from 'vitest';
import { practiceCoach } from '../src/data/practice-coach';
import { compareRun, matchMessage } from '../src/lib/practice-feedback';
import { parseProgress, emptyProgress } from '../src/lib/progress';
import { lessonOrder } from '../src/data/lessons';
describe('Your turn feedback', () => {
  it('adds exactly two graduated hints, an input change and a bilingual check to each programming lesson', () => {
    expect(Object.keys(practiceCoach)).toEqual(lessonOrder.slice(1).map((s) => s.lesson.id));
    for (const [key, { en, zh }] of Object.entries(practiceCoach)) {
      for (const meta of [en, zh]) {
        expect(meta.hints[0]).not.toEqual(meta.hints[1]);
        expect(meta.path).toHaveLength(3);
        expect(meta.transfer.length).toBeGreaterThan(10);
        expect(compareRun(meta, meta.expected).state).toBe('match');
      }
      expect(en.mode).toBe(zh.mode);
      const numbers = (s: string) =>
        s.match(/[−-]?\d+(?:\.\d+)?/g)?.map((s) => s.replace('−', '-')) ?? [];
      for (const [i, s] of [...en.hints, en.transfer].entries()) {
        expect(numbers([...zh.hints, zh.transfer][i]!), key).toEqual(numbers(s));
      }
      if (key !== 'decisions') expect(zh.expected).toBe(en.expected);
    }
  });
  it('identifies the first unexpected value, missing tail, extra result, output format or exception', () => {
    const test = practiceCoach.backprop!.en;
    expect(compareRun(test, '4 20 0')).toMatchObject({ state: 'missing', matched: 3, total: 7 });
    expect(compareRun(test, '4 -20 0')).toMatchObject({
      state: 'different',
      matched: 1,
      value: '-20',
      expect: '20',
    });
    expect(compareRun(test, '[4.0, 2.0e1, 0, 0, 0, 0, 0]')).toMatchObject({ state: 'match' });
    expect(compareRun(test, test.expected + ' 7').state).toBe('extra');
    expect(compareRun(test, '4 20 0 0 0 nan 0').state).toBe('format');
    expect(compareRun(test, ' ').state).toBe('empty');
    expect(compareRun(test, test.expected, 'ValueError').state).toBe('error');
    for (const text of ['4', 'foo', '4 3', '', '4 20 0 0 0 0 0 0', test.expected]) {
      expect(matchMessage(compareRun(test, text), 'zh', test)).toMatch(/[\u4e00-\u9fff]/);
    }
  });
  it('respects words, non-English decisions, dictionary keys and final predictions', () => {
    const c = practiceCoach['counting-words']!.en;
    expect(compareRun(c, '{"ran":1,"sat":1}').state).toBe('match');
    expect(compareRun(c, "{'sat':1, 'dog':1}").state).toBe('different');
    expect(compareRun(c, '[1, 1]').state).toBe('format');
    expect(compareRun(practiceCoach.decisions!.zh, '2\nClose').state).toBe('different');
    expect(
      compareRun(practiceCoach['training-loop']!.zh, '0 0.4186\n800 0.1667\n[0.33 1. 0.33 0.33]')
        .state,
    ).toBe('match');
    expect(compareRun(practiceCoach.limits!.en, '22.5\nTrue').state).toBe('different');
  });
  it('keeps earlier imports intact and rejects malformed output flags', () => {
    expect(parseProgress(emptyProgress())).not.toHaveProperty('outputs');
    const p = { ...emptyProgress(), outputs: { backprop: false, activation: true } };
    expect(parseProgress(p)).toEqual(p);
    for (const outputs of [true, { '../bad': true }, { exp: 'yes' }, ['activation']])
      expect(() => parseProgress({ ...p, outputs })).toThrow();
  });
});
