import { describe, expect, it } from 'vitest';
import { timelineDateIssue, timelineDateLabel } from '../src/lib/timeline-date';
import type { TimelineEvent } from '../src/lib/types';
const event = (fields: Partial<TimelineEvent>): TimelineEvent => ({
  id: 'sample', year: 1957, precision: 'year', title: { zh: '例', en: 'Example' },
  description: { zh: '例', en: 'Example' }, category: 'research', topics: [], sources: [], directions: ['logic'], ...fields,
});
const cutoff = '2026-09-04';
describe('historical date precision', () => {
  it('does not invent a day for a known month', () => {
    const month = event({ date: '1957-01', precision: 'month' });
    expect(timelineDateIssue(month, cutoff)).toBeUndefined();
    expect(timelineDateLabel(month, 'zh')).toBe('1957-01 · 精度: 月');
    expect(timelineDateLabel(month, 'en')).toBe('1957-01 · Precision: month');
  });
  it('rejects impossible calendar dates including century leap-year exceptions', () => {
    for (const date of ['1900-02-29', '1957-02-30', '1957-04-31', '1957-00-12'])
      expect(timelineDateIssue(event({ year: Number(date.slice(0, 4)), date, precision: 'day' }), cutoff)).toBeTruthy();
    expect(timelineDateIssue(event({ year: 2000, date: '2000-02-29', precision: 'day' }), cutoff)).toBeUndefined();
  });
  it('rejects invented precision and inconsistent year fields', () => {
    for (const fields of [
      { date: '1957-01', precision: 'day' }, { date: '1957-01-01', precision: 'month' },
      { date: '1958-01', precision: 'month' }, { date: '1957-01', precision: 'year' },
      { precision: 'month' }, { endYear: 1958, precision: 'year' },
    ] as Partial<TimelineEvent>[])
      expect(timelineDateIssue(event(fields), cutoff)).toBeTruthy();
  });
  it('enforces cutoff at the stated precision', () => {
    expect(timelineDateIssue(event({ year: 2026, date: cutoff, precision: 'day' }), cutoff)).toBeUndefined();
    expect(timelineDateIssue(event({ year: 2026, date: '2026-09-05', precision: 'day' }), cutoff)).toBeTruthy();
    expect(timelineDateIssue(event({ year: 2026, date: '2026-10', precision: 'month' }), cutoff)).toBeTruthy();
    expect(timelineDateIssue(event({ year: 2027 }), cutoff)).toBeTruthy();
  });
  it('validates and labels year ranges without treating them as exact dates', () => {
    const span = event({ year: 1936, endYear: 1937, precision: 'range' });
    expect(timelineDateIssue(span, cutoff)).toBeUndefined();
    expect(timelineDateLabel(span, 'en')).toBe('1936–1937 · Precision: year range');
    for (const endYear of [undefined, 1935, 2027, 1937.5])
      expect(timelineDateIssue({ ...span, endYear }, cutoff)).toBeTruthy();
  });
});
