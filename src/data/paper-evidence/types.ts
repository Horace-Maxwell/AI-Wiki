import type { Bilingual } from '../../lib/types';
/** Choose the inference supported by the text. The alternative is deliberately wrong. */
export interface EvidenceCheck {
  claim: Bilingual;
  overreach: Bilingual;
  why: Bilingual;
}
