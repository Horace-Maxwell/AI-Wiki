import katex from 'katex';
import tasks from '../data/paper-chart-questions.json';
import type { Review } from '../data/research/review';
import type { Locale } from './types';
import { contrast } from './research-comparison';

/** Build one question on the server. Keep the other papers' text out of the island. */
export function chartQuestion(review: Review, locale: Locale) {
  const { id, comparison: plot } = review;
  const q = Object.hasOwn(tasks, id) ? tasks[id as keyof typeof tasks] : undefined;
  if (plot.kind !== 'reported') {
    if (q) throw Error('Unexpected published comparison for ' + id);
    return;
  }
  if (
    !q ||
    q.pair.length !== 2 ||
    q.pair[0] === q.pair[1] ||
    !q.pair.every((i) => Number.isInteger(i) && plot.rows[i])
  )
    throw Error('Missing chart exercise for ' + id);
  const pair: [number, number] = [q.pair[0]!, q.pair[1]!];
  const [a, b] = pair;
  const numbers = pair.map((i) => plot.rows[i]![1].toFixed(plot.precision));
  const gap = contrast(plot, a, b);
  const unit =
    plot.unit === '%' ? (locale === 'zh' ? '个百分点' : 'percentage points') : plot.unit.trim();
  const term = (s: string) => (s.startsWith('-') ? '(' + s + ')' : s);
  const tex = term(numbers[1]!) + '-' + term(numbers[0]!) + '=' + gap.toFixed(plot.precision);
  return {
    find: q.find[locale],
    ask: q.ask[locale],
    why: q.why[locale],
    pair,
    tex,
    unit,
    formula: katex.renderToString(tex, {
      displayMode: false,
      output: 'htmlAndMathml',
      strict: 'error',
      trust: false,
      throwOnError: true,
    }),
    rows: pair.map((index, i) => ({
      index,
      name: plot.rows[index]![0][locale],
      printed: numbers[i]!.replace(/^-/, '−') + plot.unit,
    })),
  };
}
export type ChartQuestion = NonNullable<ReturnType<typeof chartQuestion>>;
