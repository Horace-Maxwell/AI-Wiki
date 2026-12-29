import type { EquationNotes } from './types';
import foundations from './foundations';
import inference from './inference';
import neural from './neural';
import vision from './vision';
import language from './language';
import models from './models';
import generation from './generation';
import decisions from './decisions';
import sequences from './sequences';
import robotics from './robotics';
import audit from './audit';

/** One bilingual note per outer line of each paper's exact equation.
 * Inner branches of a piecewise rule share one line. */
export const equationNotes: EquationNotes = {
  ...foundations,
  ...inference,
  ...neural,
  ...vision,
  ...language,
  ...models,
  ...generation,
  ...decisions,
  ...sequences,
  ...robotics,
  ...audit,
};
