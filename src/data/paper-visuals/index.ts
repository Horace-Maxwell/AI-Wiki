import type { Lens, PaperLesson } from '../../lib/paper-picture';
import type { Locale } from '../../lib/types';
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

const lessons: Record<string, PaperLesson> = {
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
export const illustrated = Object.keys(lessons);
export function paperLens(id: string, locale: Locale): Lens | undefined {
  const entry = lessons[id];
  return entry && { kind: entry.kind, notes: entry[locale] };
}
