import type { Locale, TimelineEvent } from './types';

/** Historical year numbering: -1 is 1 BCE; there is no year zero. */
export function timelineYearLabel(year: number, locale: Locale): string {
  return year < 0 ? (locale === 'zh' ? `公元前${-year}年` : `${-year} BCE`) : String(year);
}

export function timelineYearRangeLabel(start: number, end: number, locale: Locale): string {
  if (start < 0 && end < 0)
    return locale === 'zh' ? `公元前${-start}–${-end}年` : `${-start}–${-end} BCE`;
  if (start < 0)
    return `${timelineYearLabel(start, locale)}–${locale === 'zh' ? `公元${end}年` : `${end} CE`}`;
  return `${start}–${end}`;
}

/** An approximate interval belongs to every decade it overlaps. */
export function timelineMatchesEra(start: number, end: number, era: string): boolean {
  if (!era) return true;
  if (era === 'bce') return start < 0;
  if (!/^\d+$/.test(era)) return false;
  const decade = Number(era);
  return start <= decade + 9 && end >= decade;
}

export function timelineEras(events: TimelineEvent[]): number[] {
  const years = new Set<number>();
  for (const event of events) {
    const end = event.endYear ?? event.year;
    if (end < 1) continue;
    for (let year = Math.floor(Math.max(1, event.year) / 10) * 10; year <= end; year += 10)
      years.add(year);
  }
  return [...years].sort((a, b) => a - b);
}

/** Preserve source precision: a known month never acquires an invented day. */
export function timelineDateLabel(event: TimelineEvent, locale: Locale): string {
  const label = locale === 'zh'
    ? { year: '年', month: '月', day: '日', range: '年份区间' }
    : { year: 'year', month: 'month', day: 'day', range: 'year range' };
  const value = event.precision === 'range'
    ? timelineYearRangeLabel(event.year, event.endYear!, locale)
    : event.date ?? timelineYearLabel(event.year, locale);
  return `${value} · ${locale === 'zh' ? '精度' : 'Precision'}: ${label[event.precision]}`;
}

export function timelineDateIssue(event: TimelineEvent, cutoff: string): string | undefined {
  const lastYear = Number(cutoff.slice(0, 4));
  if (!Number.isInteger(event.year) || event.year === 0 || event.year > lastYear) return 'invalid year';
  if (event.precision === 'range') {
    if (event.date || !Number.isInteger(event.endYear) || event.endYear === 0 || event.endYear! < event.year || event.endYear! > lastYear)
      return 'invalid year range';
    return;
  }
  if (event.endYear !== undefined) return 'endYear requires range precision';
  if (event.precision === 'year') return event.date ? 'date requires month or day precision' : undefined;
  if (event.precision !== 'month' && event.precision !== 'day') return 'unknown precision';
  const pattern = event.precision === 'month' ? /^\d{4}-\d{2}$/ : /^\d{4}-\d{2}-\d{2}$/;
  if (!event.date || !pattern.test(event.date)) return 'date does not match precision';
  const [year, month, day = 1] = event.date.split('-').map(Number);
  if (year !== event.year || month < 1 || month > 12) return 'date and year disagree or month is invalid';
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (day < 1 || day > days[month - 1]) return 'invalid calendar day';
  if (event.date > cutoff.slice(0, event.date.length)) return 'date beyond edition cutoff';
}
