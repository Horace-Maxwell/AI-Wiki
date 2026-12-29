import katex from 'katex';
import { chartRecipes } from '../data/paper-chart-recipes';
import type { Review } from '../data/research/review';
import type { Locale } from './types';
import { evidenceProgram } from './paper-portable';

/** Render on the server so the island only gets pre-rendered expressions
 * for this one guide. Never turn text from the Python editor into markup. */
export function chartWork(review: Review, locale: Locale) {
  const entry = chartRecipes[review.id];
  if (review.comparison.kind === 'reported') return;
  if (!entry || entry.math.length !== review.comparison.rows.length)
    throw Error('Missing example rows for ' + review.id);
  const html = (tex: string) =>
    katex.renderToString(String.raw`\displaystyle ${tex}`, {
      output: 'htmlAndMathml',
      trust: false,
      strict: 'error',
      throwOnError: true,
    });
  return {
    note: entry.why[locale],
    rule: entry.rule ? html(entry.rule) : undefined,
    rows: entry.math.map(html),
    code: evidenceProgram(review, locale),
  };
}
export type ChartWork = NonNullable<ReturnType<typeof chartWork>>;
