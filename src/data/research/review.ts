import type { Trace } from '../../lib/paper-trace';
import type { Bilingual } from '../../lib/types';

export const t = (en: string, zh: string): Bilingual => ({ en, zh });

export interface Review {
  /** Links to the short guide's title, edition URL, authors and topic IDs. */
  id: string;
  edition: string;
  /** Papers with a standalone studio use their original demo. Other guides carry a local numerical model. */
  model?: Trace;
  question: Bilingual;
  baseline: Bilingual;
  mechanism: Bilingual;
  formula: string;
  walk: Bilingual;
  experiment: Bilingual;
  comparison: {
    /** Illustrations must never look like measurements taken from the paper. */
    kind: 'reported' | 'example';
    title: Bilingual;
    metric: Bilingual;
    unit: string;
    precision: number;
    direction: 'higher' | 'lower' | 'neutral';
    rows: [label: Bilingual, value: number][];
    /** Initial indices, [reference, comparison] */
    pair: [number, number];
    /** Source of the comparison, or specific assumptions of an illustration. */
    at: Bilingual;
  };
  interpretation: Bilingual;
  caveat: Bilingual;
  next: {
    title: string;
    url: string;
    where: Bilingual;
    lesson: Bilingual;
    guide?: string;
  };
  checks: [prompt: Bilingual, reasoning: Bilingual][];
  locations: Bilingual;
  /** Link to an exact copy only when it is different from the bibliography URL. */
  fullText?: string;
}
