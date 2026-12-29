import type { Locale } from './types';
import type { Review } from '../data/research/review';
import type { PaperDemo } from '../data/paper-experiments';
import { paperLens } from '../data/paper-visuals';
import { readTrace } from './paper-trace';
import { readStudio } from './paper-lab-url';
import { drawPaper } from './paper-pictures';
import { readNote } from './paper-picture';
import { studioFrame } from './paper-pictures/studios';

/** Resolve the precise diagram a reader sees at this calculation link. */
export function comparisonFrame(
  review: Review,
  demo: PaperDemo | undefined,
  locale: Locale,
  url: string,
  step: number,
) {
  const qs = url.split('#')[0]!;
  if (review.model) {
    const row = review.model.rows[readTrace(review.model, qs).index]!;
    const lens = paperLens(review.id, locale)!;
    return {
      marks: drawPaper(lens.kind, locale, row, step),
      note: readNote(lens.notes[step]!, row),
    };
  }
  const s = readStudio(demo!, qs);
  const input = demo!.kind === 'patch' ? 2 ** s.value : s.value;
  return studioFrame(demo!.kind, input, locale, step, s.mode, s.focus);
}
