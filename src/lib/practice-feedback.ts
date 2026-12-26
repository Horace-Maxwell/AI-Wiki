import type { Coach } from '../data/practice-coach';
import type { Locale } from './types';

export type Match = {
  state: 'match' | 'empty' | 'missing' | 'extra' | 'different' | 'format' | 'error';
  matched: number;
  total: number;
  value?: string;
  expect?: string;
};
const numeric = /^[+-]?(?:(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?)$/i;
const parts = (text: string) => text.split(/[\s,\[\]()]+/u).filter(Boolean);
const textLines = (text: string) =>
  text
    .trim()
    .replaceAll('\r\n', '\n')
    .split('\n')
    .map((s) => s.trim().replace(/"/g, "'").replace(/\s+/gu, ' '));
const counts = (text: string) => {
  const body = text.trim();
  if (!/^\{\s*(?:['"][a-z]+['"]\s*:\s*\d+\s*,\s*)*['"][a-z]+['"]\s*:\s*\d+\s*\}$/.test(body))
    return [];
  return body
    .slice(1, -1)
    .replace(/['"\s]/g, '')
    .split(',')
    .sort();
};

/** A check of printed values, never a proof of the learner's method.
 * Ignore NumPy padding, brackets and comma-separated vs space-separated
 * numbers. Numeric tolerance only compensates floating-point roundoff. */
export function compareRun(
  { expected, mode }: Pick<Coach, 'expected' | 'mode'>,
  output: string,
  error = '',
): Match {
  const split = mode === 'words' ? textLines : mode === 'counts' ? counts : parts;
  const reference = split(expected);
  const total = reference.length;
  if (error) return { state: 'error', matched: 0, total };
  if (!output.trim()) return { state: 'empty', matched: 0, total };
  const chosen = mode === 'training' ? output.trim().split('\n').at(-1)! : output;
  const actual = split(chosen);
  if (!actual.length) return { state: 'format', matched: 0, total };
  let matched = 0;
  for (const want of reference) {
    const item = actual[matched];
    if (!item) return { state: 'missing', matched, total, expect: want };
    const number = numeric.test(want) && mode !== 'words';
    if (number && !numeric.test(item))
      return { state: 'format', matched, total, value: item.slice(0, 55) };
    if (number ? Math.abs(Number(want) - Number(item)) > 1e-7 : item !== want) {
      return { state: 'different', matched, total, value: item.slice(0, 85), expect: want };
    }
    matched++;
  }
  return actual.length > total
    ? { state: 'extra', matched, total, value: actual[matched]!.slice(0, 65) }
    : { state: 'match', matched, total };
}
export function matchMessage(m: Match, locale: Locale, coach: Coach) {
  const zh = locale === 'zh';
  const { matched, total, state } = m;
  const amount = total - matched;
  const line = coach.mode === 'words';
  switch (state) {
    case 'match':
      return zh ? '本例输出一致。' : 'The output matches this example.';
    case 'error':
      return zh
        ? '先看错误消息的最后一行，再回到它提到的代码行。'
        : 'Read the last line of the error, then check the line of code it points to.';
    case 'empty':
      return zh
        ? '程序跑完了。用 print( ) 把你算出的结果显示出来。'
        : 'The program finished. Use print( ) to show what you calculated.';
    case 'different':
      return zh
        ? `第 ${matched + 1} ${line ? '行' : '项'}与示例不同。`
        : `${line ? 'Line' : 'Result'} ${matched + 1} differs from the example.`;
    case 'format':
      return coach.mode === 'counts'
        ? zh
          ? '把词和次数作为一个 Python 字典打印出来。'
          : 'Print one Python dictionary of words and counts.'
        : zh
          ? '只打印题目要求的值，检查有没有多余的标签或说明。'
          : 'Print only the requested values. Check for extra labels or comments in the output.';
    case 'extra':
      return zh
        ? '前面的结果都对。检查是否还打印了额外的值。'
        : 'The expected results match. Look for extra values printed after them.';
    case 'missing':
      return zh
        ? `前 ${matched} ${line ? '行' : '项'}正确，还差 ${amount} ${line ? '行' : '项'}。`
        : `${matched === 1 ? 'The first ' + (line ? 'line' : 'value') + ' matches' : `The first ${matched} ${line ? 'lines' : 'values'} match`}. ${amount} more to print.`;
  }
}
