import type { Bilingual } from './types';

export type TraceMode = 'experiment' | 'proof' | 'argument' | 'system';
export type Stage = {
  label: Bilingual;
  /** A mathematical expression with placeholders for the input and two previous results. */
  tex: string;
};
type Work = Stage & { compute: (x: number, a: number, b: number) => number };
export interface Trace {
  title: Bilingual;
  input: Bilingual;
  note: Bilingual;
  start: number;
  mode: TraceMode;
  steps: Stage[];
  /** Scenarios are computed at build time in full precision. No formulas are evaluated from user input. */
  rows: number[][];
}

export function trace(
  mode: TraceMode,
  title: Bilingual,
  input: Bilingual,
  note: Bilingual,
  start: number,
  xs: number[],
  ...work: [Work, Work, Work]
): Trace {
  if (
    xs.length < 3 ||
    xs.length > 31 ||
    !Number.isInteger(start) ||
    start < 0 ||
    start >= xs.length
  )
    throw Error('Invalid paper dial');
  const rows = xs.map((x, i) => {
    if (i > 0 && x <= xs[i - 1]!) throw Error('Unordered dial');
    const row = [x];
    for (const item of work) row.push(item.compute(x, row[1]!, row[2]!));
    if (!row.every(Number.isFinite)) throw Error('Invalid numerical walkthrough');
    return row;
  });
  return {
    mode,
    title,
    input,
    note,
    start,
    rows,
    steps: work.map(({ label, tex }) => ({ label, tex })),
  };
}

export function traceValue(x: number) {
  if (!Number.isFinite(x)) throw Error('Invalid trace number');
  if (x === 0) return '0';
  // Use significant digits for tiny probabilities, never five fixed decimal places.
  // Preserve short terminating decimals such as 0.001953125 in the RT-2 example.
  const short = Number(x.toPrecision(12));
  if (String(short).length <= 11) return String(short);
  return String(Number(x.toPrecision(7)));
}

/** Parenthesize negative inputs and use an approximation if *any* operand is rounded. */
export function traceMath(t: Trace, step: number, index: number) {
  const row = t.rows[index]!;
  const display = (n: number) =>
    traceValue(n).replace(/e([+-]?\d+)$/, (_, exp) => '\\times 10^{' + Number(exp) + '}');
  const tex = t.steps[step]!.tex;
  let exact = true;
  const value = (n: number) => {
    if (!Number.isFinite(n)) throw Error('Invalid trace reference');
    if (Number(traceValue(n)) !== n) exact = false;
    const shown = display(n);
    return n < 0 || shown.includes('\\times') ? '(' + shown + ')' : shown;
  };
  const sub = tex.replace(/@[xab]/g, (k) => value(row['xab'.indexOf(k[1]!)]!));
  const result = row[step + 1]!;
  value(result);
  return sub + (exact ? '=' : '\\approx ') + display(result);
}

export function readTrace(t: Trace, search: string) {
  const params = new URLSearchParams(search);
  const pick = (k: string, limit: number, def: number) => {
    const s = params.get(k) ?? '';
    return /^[1-9][0-9]?$/.test(s) && Number(s) <= limit ? Number(s) - 1 : def;
  };
  return { index: pick('case', t.rows.length, t.start), step: pick('part', t.steps.length, 0) };
}
export function traceURL(href: string, t: Trace, index: number, step: number) {
  const url = new URL(href);
  for (const [key, n, def] of [
    ['case', index, t.start],
    ['part', step, 0],
  ] as const) {
    if (n === def) url.searchParams.delete(key);
    else url.searchParams.set(key, String(n + 1));
  }
  url.hash = 'model';
  return url;
}
