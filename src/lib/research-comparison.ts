import type { Review } from '../data/research/review';

type Plot = Review['comparison'];
/** Compute in units of the last printed decimal place, so a displayed tie
 * is a tie and the difference never says −0.0. A % gap uses points. */
export function contrast(plot: Plot, a: number, b: number) {
  const units = 10 ** plot.precision;
  const read = (i: number) => {
    if (!Number.isInteger(i) || !plot.rows[i]) throw new RangeError('comparison index');
    return Math.round(plot.rows[i]![1] * units);
  };
  return (read(b) - read(a)) / units;
}
export function rangeOf(plot: Plot) {
  const values = plot.rows.map((r) => r[1]);
  const min = Math.min(0, ...values);
  const max = Math.max(0, ...values);
  const span = max - min || 1;
  // With almost equal scores we offer a separate, explicitly labelled dot
  // plot. Bars always include zero.
  const low = Math.min(...values),
    high = Math.max(...values);
  const step = 10 ** -plot.precision;
  const margin = Math.max(step, (high - low) * 0.12);
  const dots = high > low && high - low < span * 0.4;
  return {
    min,
    max,
    span,
    dots,
    low: Math.floor((low - margin) / step) * step,
    high: Math.ceil((high + margin) / step) * step,
  };
}

export interface ViewState {
  pair: [number, number];
  zoom: boolean;
}

/** A link may request a comparison from an older guide. Ignore invalid row numbers. */
export function comparisonRows(params: URLSearchParams, count: number): [number, number] | null {
  const rows = params.get('rows')?.match(/^(\d{1,3})-(\d{1,3})$/);
  if (!rows) return null;
  const a = Number(rows[1]) - 1,
    b = Number(rows[2]) - 1;
  return a >= 0 && a < count && b >= 0 && b < count ? [a, b] : null;
}

export function readComparison(plot: Plot, search: string): ViewState {
  const params = new URLSearchParams(search);
  const pair = comparisonRows(params, plot.rows.length);
  if (!pair) return { pair: plot.pair, zoom: false };
  return { pair, zoom: params.get('scale') === 'dots' && rangeOf(plot).dots };
}

export function comparisonLink(href: string, view: ViewState | null) {
  const url = new URL(href);
  url.searchParams.delete('scale');
  url.searchParams.delete('rows');
  if (view) {
    url.searchParams.set('rows', view.pair.map((i) => i + 1).join('-'));
    if (view.zoom) url.searchParams.set('scale', 'dots');
  }
  url.hash = 'research';
  return url;
}
