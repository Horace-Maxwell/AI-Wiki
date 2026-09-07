import { describe, expect, it } from 'vitest';
import { timelineDateIssue, timelineDateLabel, timelineYearRangeLabel, timelineMatchesEra, timelineEras } from '../src/lib/timeline-date';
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
  it('labels BCE dates and cross-era intervals without a year zero', () => {
    expect(timelineDateLabel(event({year: -350}), 'en')).toBe('350 BCE · Precision: year');
    const span = event({year: -400, endYear: -301, precision: 'range'});
    expect(timelineDateIssue(span, cutoff)).toBeUndefined();
    expect(timelineDateLabel(span, 'zh')).toBe('公元前400–301年 · 精度: 年份区间');
    expect(timelineYearRangeLabel(-2, 3, 'en')).toBe('2 BCE–3 CE');
    expect(timelineYearRangeLabel(-2, 3, 'zh')).toBe('公元前2年–公元3年');
    for (const fields of [{year: 0}, {year: -2, endYear: 0, precision: 'range'},
      {year: -301, endYear: -400, precision: 'range'}] as Partial<TimelineEvent>[])
      expect(timelineDateIssue(event(fields), cutoff)).toBeTruthy();
  });
  it('includes approximate ranges in every overlapping decade', () => {
    expect(timelineEras([event({year: 1898, endYear: 1912, precision: 'range'})])).toEqual([1890,1900,1910]);
    for (const decade of ['1890','1900','1910']) expect(timelineMatchesEra(1898,1912,decade)).toBe(true);
    for (const decade of ['1880','1920','bce','unknown']) expect(timelineMatchesEra(1898,1912,decade)).toBe(false);
    expect(timelineEras([event({year:-400,endYear:-201,precision:'range'})])).toEqual([]);
    expect(timelineMatchesEra(-400,-201,'bce')).toBe(true);
    expect(timelineMatchesEra(-400,-201,'0')).toBe(false);
    expect(timelineMatchesEra(-2,3,'bce')).toBe(true);
    expect(timelineMatchesEra(-2,3,'0')).toBe(true);
    expect(timelineMatchesEra(1900,1900,'')).toBe(true);
  });
});
