import type { PaperDemo } from '../data/paper-experiments';
import { paperStart, recoverPaper } from './paper-equations';

export type PaperLabState = ReturnType<typeof paperStart>;

/** Studio input, tab and inspected element are one-based in shared links.
 * The raw slider is logarithmic in the patch-size lab and discontinuous
 * across all examples. Encoding an index avoids floating-point URL drift. */
export function studioIndex(e: PaperDemo, value: number) {
  return Math.round((value - e.min) / e.step);
}
export function readStudio(e: PaperDemo, search: string): PaperLabState {
  const qs = new URLSearchParams(search);
  const start = paperStart(e);
  const sample = qs.get('sample');
  const pick = (s: string | null, fallback: number) =>
    s && /^[1-9]\d{0,3}$/.test(s) ? Number(s) - 1 : fallback;
  const index = pick(sample, studioIndex(e, start.value));
  if (
    sample !== null &&
    (index < 0 || index > studioIndex(e, e.max) || String(index + 1) !== sample)
  )
    return start;
  return recoverPaper(e, {
    value: Number((e.min + index * e.step).toFixed(9)),
    mode: pick(qs.get('mode'), start.mode),
    focus: pick(qs.get('focus'), start.focus),
  });
}

/** The three teaching frames are independent of the simulator controls. */
export function readStudioPart(search: string) {
  const part = new URLSearchParams(search).get('part');
  return part === '3' ? 2 : part === '2' ? 1 : 0;
}
export function studioURL(href: string, e: PaperDemo, state: PaperLabState, step = 0) {
  const url = new URL(href);
  const start = paperStart(e);
  for (const [key, value, fallback] of [
    ['sample', studioIndex(e, state.value), studioIndex(e, start.value)],
    ['mode', state.mode, start.mode],
    ['focus', state.focus, start.focus],
    ['part', step, 0],
  ] as const) {
    if (value === fallback) url.searchParams.delete(key);
    else url.searchParams.set(key, String(value + 1));
  }
  url.hash = 'try';
  return url;
}
