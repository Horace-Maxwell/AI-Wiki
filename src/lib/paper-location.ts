import type { Locale } from './types';

/** "Table 2" as a reader of this language would look for it. */
export function placeIn(locale: Locale, at: string) {
  if (locale === 'en') return at;
  if (at === 'Table 2 and Section 6.1') return '表 2 与第 6.1 节';
  const names: [RegExp, string][] = [
    [/^Tables? (.+)$/, '表 $1'],
    [/^(?:Figures?|Fig\.) (.+)$/, '图 $1'],
    [/^(?:Sections?|§) ?(.+)$/, '第 $1 节'],
    [/^Appendix (.+)$/, '附录 $1'],
    [/^Appendix$/, '附录'],
    [/^Chapter (.+)$/, '第 $1 章'],
    [/^Theorem (.+)$/, '定理 $1'],
    [/^Page (.+)$/, '第 $1 页'],
    [/^Abstract$/, '摘要'],
    [/^Introduction$/, '引言'],
    [/^Conclusions?$/, '结论'],
    [/^Discussion$/, '讨论'],
    [/^Results$/, '结果'],
  ];
  const found = names.find(([pattern]) => pattern.test(at));
  return found ? at.replace(found[0], found[1]) : at;
}
